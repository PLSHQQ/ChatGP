import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.zip.GZIPInputStream;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.BlockData;
import org.bukkit.command.*;
import org.bukkit.event.*;
import org.bukkit.event.player.PlayerLoginEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;

/** Staging-only migration. No automatic writes, no changes outside the exact generated race-world delta. */
public final class MapDelta extends JavaPlugin implements Listener {
    record Cell(int x,int y,int z,BlockData oldData,BlockData newData){}
    final List<Cell> cells=new ArrayList<>();
    boolean busy;
    @Override public void onEnable(){
        saveDefaultConfig();
        getServer().getPluginManager().registerEvents(this,this);
        getCommand("sbrmapdelta").setExecutor(this::command);
        try{
            Map<String,BlockData> palette=new HashMap<>();
            byte[] raw;try(InputStream input=new GZIPInputStream(getResource("terrain_delta.tsv.gz"))){raw=input.readAllBytes();}
            String actual=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));
            if(!actual.equals(getResourceHash()))throw new IOException("delta hash mismatch");
            Set<String> unique=new HashSet<>();
            for(String line:new String(raw,StandardCharsets.UTF_8).split("\n")){
                String[] p=line.split("\t");if(p.length!=5)throw new IOException("bad row");
                int x=Integer.parseInt(p[0]),y=Integer.parseInt(p[1]),z=Integer.parseInt(p[2]);
                if(x<0||x>=9*1024||x%1024>401||y<64||y>160||z<0||z>253||!unique.add(x+":"+y+":"+z))throw new IOException("invalid cell");
                BlockData a=palette.computeIfAbsent(p[3],Bukkit::createBlockData),b=palette.computeIfAbsent(p[4],Bukkit::createBlockData);
                if(a.equals(b))continue;cells.add(new Cell(x,y,z,a,b));
            }
            getLogger().info("Delta loaded, "+cells.size()+" state changes; armed="+getConfig().getBoolean("staging-armed",false));
        }catch(Exception ex){cells.clear();getLogger().severe("Delta held: "+ex.getMessage());}
    }
    String getResourceHash()throws IOException{try(InputStream in=getResource("delta.sha256")){return new String(in.readAllBytes(),StandardCharsets.UTF_8).trim();}}
    @EventHandler public void during(PlayerLoginEvent e){if(busy)e.disallow(PlayerLoginEvent.Result.KICK_OTHER,"Тестовая карта обновляется. Подключение позже.");}
    boolean command(CommandSender sender,Command c,String label,String[] args){
        if(!(sender instanceof ConsoleCommandSender))return true;
        String op=args.length==1?args[0]:"status";
        if(op.equals("status")){sender.sendMessage("Staging delta cells="+cells.size()+", busy="+busy+", armed="+getConfig().getBoolean("staging-armed",false));return true;}
        if(!Set.of("verify","apply","rollback").contains(op)||busy||cells.isEmpty()||!getConfig().getBoolean("staging-armed",false)||!Bukkit.getOnlinePlayers().isEmpty()){
            sender.sendMessage("Refused: staging copy must be explicitly armed, empty and idle.");return true;}
        World w=Bukkit.getWorld("plcraft_frontier_v1");
        if(w==null||!w.getName().equals("plcraft_frontier_v1")){sender.sendMessage("Refused: exact race world absent.");return true;}
        busy=true;
        new BukkitRunnable(){
            int i,oldCount,newCount,conflicts,changed;boolean writing;
            public void run(){
                if(!Bukkit.getOnlinePlayers().isEmpty()){finish("Refused: players connected; no more changes.");return;}
                int limit=Math.min(cells.size(),i+256);
                for(;i<limit;i++){
                    Cell d=cells.get(i);Block b=w.getBlockAt(d.x,d.y,d.z);BlockData actual=b.getBlockData();
                    boolean old=actual.equals(d.oldData),fresh=actual.equals(d.newData);
                    if(!old&&!fresh){
                        conflicts++;
                        if(conflicts<=5)getLogger().warning("Conflict "+d.x+","+d.y+","+d.z+" actual="+actual.getAsString());
                        if(writing){finish("Partial staging write stopped; conflict, changed="+changed+". Restore your staging copy or rerun verified inverse.");return;}
                    }else if(!writing){if(old)oldCount++;else newCount++;}
                    else if(op.equals("apply")&&old){b.setBlockData(d.newData,false);changed++;}else if(op.equals("rollback")&&fresh){b.setBlockData(d.oldData,false);changed++;}
                }
                if(i==cells.size()){
                    if(!writing){getLogger().info("PREFLIGHT old="+oldCount+" new="+newCount+" conflicts="+conflicts);
                        if(conflicts!=0||op.equals("verify")){finish("Verified scan, no writes; conflicts="+conflicts);return;}
                        writing=true;i=0;return;
                    }
                    finish("STAGING "+op+" complete, changed="+changed);
                }
            }
            void finish(String msg){cancel();busy=false;getLogger().info(msg);}
        }.runTaskTimer(this,1,1);
        return true;
    }
}

import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.*;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.scheduler.BukkitRunnable;
import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public final class MapQa extends JavaPlugin {
    @Override public void onEnable(){getCommand("sbrmapqa").setExecutor(this::start);}
    private boolean running;
    boolean start(CommandSender sender,Command cmd,String label,String[] args){
        if(!(sender instanceof ConsoleCommandSender)||running)return true;
        World w=Bukkit.getWorld("plcraft_frontier_v1");if(w==null){getLogger().severe("missing generated race world");return true;}
        try{
            List<String> checks;
            try(BufferedReader br=new BufferedReader(new InputStreamReader(getResource("checks.tsv"),StandardCharsets.UTF_8))){checks=br.lines().toList();}
            running=true;
            new BukkitRunnable(){int i,pass;public void run(){
                try{
                    String[] p=checks.get(i).split("\t");int x=Integer.parseInt(p[1]),y=Integer.parseInt(p[2]),z=Integer.parseInt(p[3]);
                    Block b=w.getBlockAt(x,y,z);String actual=b.getType().getKey().toString();if(actual.equals(p[4]))pass++;else getLogger().severe("FAIL "+p[0]+" expected "+p[4]+" got "+actual);
                    i++;
                    if(i==checks.size()){
                        cancel();getLogger().info("MAP_NATIVE "+pass+"/"+checks.size()+" actual generated world block checks");
                        visual(w);running=false;
                    }
                }catch(Exception e){getLogger().severe(e.toString());running=false;cancel();}
            }}.runTaskTimer(this,1,1);
        }catch(Exception e){getLogger().severe(e.toString());}
        return true;
    }
    void visual(World w)throws Exception{
        Plugin owner=Bukkit.getPluginManager().getPlugin("PLCraftSBRStory");ClassLoader loader=owner.getClass().getClassLoader();
        Class<?> eClass=loader.loadClass("ru.plcraft.sbrstory.Encounter"),pClass=loader.loadClass("ru.plcraft.sbrstory.Encounter$Profile"),vClass=loader.loadClass("ru.plcraft.sbrstory.EncounterVisual");
        Field f=eClass.getDeclaredField("PROFILES");f.setAccessible(true);Map<?,?> profiles=(Map<?,?>)f.get(null);
        Constructor<?> ec=eClass.getDeclaredConstructor(pClass,long.class);ec.setAccessible(true);
        Constructor<?> vc=vClass.getDeclaredConstructor();vc.setAccessible(true);
        Method draw=vClass.getDeclaredMethod("draw",Player.class,Plugin.class,Location.class,eClass),clear=vClass.getDeclaredMethod("clear");
        draw.setAccessible(true);clear.setAccessible(true);
        Field parts=vClass.getDeclaredField("parts");parts.setAccessible(true);
        int[] showed={0};
        Player fixture=(Player)java.lang.reflect.Proxy.newProxyInstance(Player.class.getClassLoader(),new Class<?>[]{Player.class},(o,m,a)->{
            return switch(m.getName()){case "getWorld" -> w;case "showEntity" -> {showed[0]++;yield null;}default -> throw new UnsupportedOperationException(m.getName());};
        });
        int tests=0;
        Location l=new Location(w,40,100,100);w.getChunkAt(l);
        for(Object profile:profiles.values()){
            Object en=ec.newInstance(profile,0L),vis=vc.newInstance();
            draw.invoke(vis,fixture,owner,l,en);
            List<?> actual=(List<?>)parts.get(vis);if(actual.size()<5||actual.size()>6)throw new IllegalStateException("bad display count");
            for(Object x:actual){Display d=(Display)x;if(d.isVisibleByDefault()||d.isPersistent()||!d.isInvulnerable()||d instanceof Damageable)throw new IllegalStateException("unsafe display");tests++;}
            int before=actual.size();draw.invoke(vis,fixture,owner,l.clone().add(1,0,0),en);if(actual.size()!=before)throw new IllegalStateException("duplicate display spawn");tests++;
            clear.invoke(vis);if(!actual.isEmpty())throw new IllegalStateException("not cleared");tests++;
        }
        getLogger().info("DISPLAY_NATIVE "+tests+" checks; profiles="+profiles.size()+"; fixture showEntity calls="+showed[0]+"; no real client");
    }
}

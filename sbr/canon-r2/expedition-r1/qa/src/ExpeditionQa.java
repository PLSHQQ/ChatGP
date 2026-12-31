import java.lang.reflect.*;
import org.bukkit.*;
import org.bukkit.attribute.*;
import org.bukkit.command.*;
import org.bukkit.entity.Horse;
import org.bukkit.plugin.*;
import org.bukkit.plugin.java.JavaPlugin;
public final class ExpeditionQa extends JavaPlugin{
 int tests;
 @Override public void onEnable(){getCommand("expeditionqa").setExecutor(this::run);}
 void ok(boolean v,String s){if(!v)throw new IllegalStateException(s);tests++;}
 boolean eq(double a,double b){return Math.abs(a-b)<.000001;}
 boolean run(CommandSender sender,Command command,String label,String[] args){
  if(!(sender instanceof ConsoleCommandSender))return true;
  Horse h=null,h2=null;
  try{
   Plugin plugin=Bukkit.getPluginManager().getPlugin("PLCraftSBRExpedition");ClassLoader l=plugin.getClass().getClassLoader();
   Class<?> lease=l.loadClass("ru.plcraft.sbrexpedition.SpeedLease");
   Constructor<?> ctor=lease.getDeclaredConstructor(NamespacedKey.class);ctor.setAccessible(true);
   Method apply=lease.getDeclaredMethod("apply",Horse.class,double.class),clear=lease.getDeclaredMethod("clear");apply.setAccessible(true);clear.setAccessible(true);
   NamespacedKey key=new NamespacedKey(plugin,"condition_speed"),other=new NamespacedKey(this,"unrelated");
   World w=Bukkit.getWorld("plcraft_frontier_v1");Location loc=new Location(w,40,100,100);w.getChunkAt(loc);
   h=w.spawn(loc,Horse.class,x->{x.setPersistent(false);x.setGravity(false);x.setAI(false);});
   h2=w.spawn(loc.clone().add(2,0,0),Horse.class,x->{x.setPersistent(false);x.setGravity(false);x.setAI(false);});
   AttributeInstance a=h.getAttribute(Attribute.MOVEMENT_SPEED),b=h2.getAttribute(Attribute.MOVEMENT_SPEED);double original=a.getBaseValue(),original2=b.getBaseValue();
   a.addTransientModifier(new AttributeModifier(other,.02,AttributeModifier.Operation.ADD_NUMBER));double combined=a.getValue();
   Object obj=ctor.newInstance(key);
   apply.invoke(obj,h,.82);ok(eq(a.getBaseValue(),original),"base unchanged");ok(eq(a.getValue(),combined*.82),"actual speed factor");ok(a.getModifier(other)!=null,"other modifier preserved");
   apply.invoke(obj,h,.82);ok(eq(a.getValue(),combined*.82),"idempotent apply");
   a.setBaseValue(original+.02);ok(eq(a.getValue(),(original+.04)*.82),"native base speed update still multiplied");
   apply.invoke(obj,h,.96);ok(eq(a.getValue(),(original+.04)*.96),"new speed factor");
   apply.invoke(obj,h2,.80);ok(a.getModifier(key)==null&&a.getModifier(other)!=null,"old horse cleanup");ok(eq(b.getBaseValue(),original2)&&eq(b.getValue(),original2*.80),"new horse speed");
   clear.invoke(obj);ok(b.getModifier(key)==null&&eq(b.getValue(),original2),"clear");
   apply.invoke(obj,h2,1.2);ok(b.getModifier(key)==null,"invalid bonus rejected");
   apply.invoke(obj,h2,.79);clear.invoke(obj);ok(eq(b.getValue(),original2),"safe off cleanup");
   getLogger().info("EXPEDITION_NATIVE PASS "+tests+" actual Bukkit horse attribute checks; no real player fixture.");
  }catch(Exception e){getLogger().severe("EXPEDITION_NATIVE FAIL "+e);e.printStackTrace();}
  finally{if(h!=null)h.remove();if(h2!=null)h2.remove();}
  return true;
 }
}

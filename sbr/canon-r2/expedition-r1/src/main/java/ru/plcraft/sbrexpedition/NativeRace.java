package ru.plcraft.sbrexpedition;
import java.lang.reflect.*;
import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.Plugin;
final class NativeRace {
    final Plugin plugin;final Field rides,track,mode,course,number,cp,horse,countdown,settling,finishing,engine,energy,sprint;
    final Method at,toLocation;
    NativeRace(Plugin p)throws Exception{
        if(p==null||!p.isEnabled()||!p.getDescription().getVersion().equals("1.1.1")||!p.getClass().getName().equals("ru.plcraft.frontier.Frontier"))throw new IllegalArgumentException("Expected Frontier 1.1.1");
        plugin=p;Class<?> f=p.getClass();ClassLoader l=f.getClassLoader();
        Class<?> r=l.loadClass("ru.plcraft.frontier.Ride"),c=l.loadClass("ru.plcraft.frontier.Course"),pt=l.loadClass("ru.plcraft.frontier.Course$Point"),en=l.loadClass("ru.plcraft.frontier.Rules$Engine");
        rides=field(f,"rides",Map.class);track=field(f,"track",World.class);mode=field(r,"mode",l.loadClass("ru.plcraft.frontier.Rules$Mode"));course=field(r,"course",c);number=field(c,"number",int.class);
        cp=field(r,"cp",int.class);horse=field(r,"horse",Horse.class);countdown=field(r,"countdown",int.class);settling=field(r,"settling",int.class);finishing=field(r,"finishing",int.class);
        engine=field(r,"engine",en);energy=field(en,"energy",int.class);sprint=field(en,"sprint",boolean.class);
        at=c.getDeclaredMethod("at",String.class);at.setAccessible(true);toLocation=r.getDeclaredMethod("at",pt,double.class);toLocation.setAccessible(true);
        if(at.getReturnType()!=pt||toLocation.getReturnType()!=Location.class)throw new IllegalArgumentException("Location signature");
    }
    static Field field(Class<?> c,String n,Class<?> t)throws Exception{Field f=c.getDeclaredField(n);if(f.getType()!=t)throw new IllegalArgumentException("Field "+n);f.setAccessible(true);return f;}
    int active()throws Exception{return ((Map<?,?>)rides.get(plugin)).size();}
    record Info(Object identity,int stage,int cp,Horse horse,boolean mounted,boolean running,int energy,boolean sprint,Location rest1,Location rest2){}
    Info read(Player p)throws Exception{
        if(!plugin.isEnabled()||track.get(plugin)!=p.getWorld())return null;
        Object r=((Map<?,?>)rides.get(plugin)).get(p.getUniqueId());if(r==null||!((Enum<?>)mode.get(r)).name().equals("RACE"))return null;
        Object c=course.get(r),e=engine.get(r);if(c==null||e==null)return null;
        int stage=number.getInt(c),k=cp.getInt(r);if(stage<1||stage>9||k<0||k>5)return null;
        Horse h=(Horse)horse.get(r);boolean mounted=h!=null&&h.isValid()&&p.getVehicle()==h;
        boolean running=countdown.getInt(r)<=0&&settling.getInt(r)<=0&&finishing.getInt(r)<=0;
        Location a=rest(r,c,"rest1"),b=rest(r,c,"rest2");
        return new Info(r,stage,k,h,mounted,running,energy.getInt(e),sprint.getBoolean(e),a,b);
    }
    Location rest(Object r,Object c,String name)throws Exception{
        Object point=at.invoke(c,name);return point==null?null:(Location)toLocation.invoke(r,point,0.0);
    }
}

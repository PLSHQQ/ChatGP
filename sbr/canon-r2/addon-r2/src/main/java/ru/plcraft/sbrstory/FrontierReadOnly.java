package ru.plcraft.sbrstory;
import java.lang.reflect.*;
import java.util.*;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.entity.Horse;
import org.bukkit.entity.Player;
import org.bukkit.plugin.Plugin;

/** Adapter for exact Frontier 1.1.1 internal schema. Only reads native state, never sets fields. */
final class FrontierReadOnly {
    final Plugin plugin;
    final Field rides, track, mode, course, number, cp, horse, countdown, settling, finishing, alt;
    final Method courseAt, rideAt;
    FrontierReadOnly(Plugin p) throws ReflectiveOperationException {
        plugin=p;
        if(!p.getDescription().getVersion().equals("1.1.1"))throw new IllegalArgumentException("Expected Frontier 1.1.1");
        Class<?> f=p.getClass();if(!f.getName().equals("ru.plcraft.frontier.Frontier"))throw new IllegalArgumentException("Unexpected Frontier main class");
        ClassLoader l=f.getClassLoader();Class<?> r=l.loadClass("ru.plcraft.frontier.Ride"),c=l.loadClass("ru.plcraft.frontier.Course"),pt=l.loadClass("ru.plcraft.frontier.Course$Point");
        rides=field(f,"rides",Map.class);track=field(f,"track",World.class);mode=field(r,"mode",l.loadClass("ru.plcraft.frontier.Rules$Mode"));course=field(r,"course",c);number=field(c,"number",int.class);cp=field(r,"cp",int.class);horse=field(r,"horse",Horse.class);countdown=field(r,"countdown",int.class);settling=field(r,"settling",int.class);finishing=field(r,"finishing",int.class);alt=field(r,"alt",boolean.class);
        courseAt=method(c,"at",pt,String.class);rideAt=method(r,"at",Location.class,pt,double.class);
    }
    private static Field field(Class<?> owner,String name,Class<?> type)throws ReflectiveOperationException{
        Field f=owner.getDeclaredField(name);if(!f.getType().equals(type))throw new NoSuchFieldException(name+" type differs");f.setAccessible(true);return f;
    }
    private static Method method(Class<?> owner,String name,Class<?> type,Class<?>... args)throws ReflectiveOperationException{
        Method m=owner.getDeclaredMethod(name,args);if(!m.getReturnType().equals(type))throw new NoSuchMethodException(name+" type differs");m.setAccessible(true);return m;
    }
    record Native(Object identity,int stage,int cp,boolean mounted,boolean running,boolean alternative,Location relic,boolean finishing){}
    Native read(Player p)throws ReflectiveOperationException {
        if(!plugin.isEnabled()||track.get(plugin)!=p.getWorld())return null;
        Object r=((Map<?,?>)rides.get(plugin)).get(p.getUniqueId());
        if(r==null||!((Enum<?>)mode.get(r)).name().equals("RACE"))return null;
        Object c=course.get(r);if(c==null)return null;int n=number.getInt(c),k=cp.getInt(r);if(n<1||n>9||k<0||k>5)return null;
        Horse h=(Horse)horse.get(r);boolean mounted=h!=null&&h.isValid()&&p.getVehicle()==h;
        boolean done=finishing.getInt(r)>0;
        boolean running=countdown.getInt(r)<=0&&settling.getInt(r)<=0&&!done;
        Location relic=null;if(n==2){Object point=courseAt.invoke(c,"relic");if(point!=null)relic=(Location)rideAt.invoke(r,point,0.0);}
        return new Native(r,n,k,mounted,running,alt.getBoolean(r),relic,done);
    }
}

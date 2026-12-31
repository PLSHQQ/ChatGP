package ru.plcraft.sbrstory;

import java.util.*;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.event.player.PlayerChangedWorldEvent;
import org.bukkit.plugin.Plugin;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;
import org.bukkit.util.RayTraceResult;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.ClickEvent;
import net.kyori.adventure.text.format.NamedTextColor;
import static ru.plcraft.sbrstory.StoryCatalog.*;
import static ru.plcraft.sbrstory.StoryProgress.*;

/** A bounded optional layer over existing SBR rides. No world/horse/inventory/score writes. */
public final class SbrStoryPlugin extends JavaPlugin implements Listener, CommandExecutor {
    private static final String PREFIX="§6[SBR: сюжет] §r";
    private final Map<UUID,Run> sessions=new HashMap<>();
    private final Set<UUID> opted=new HashSet<>();
    private FrontierReadOnly adapter;
    private boolean enabled;
    private long clock;
    private static final class Run {
        final Object identity;
        final StoryProgress story=new StoryProgress();
        Location previous, aim, danger;
        Mission rendered;
        long dangerDue, nextDanger, lastNotice;
        double speed;
        boolean finishNotified;
        Run(Object identity){this.identity=identity;}
        void clearVisual(){aim=null;danger=null;rendered=null;dangerDue=nextDanger=0;}
    }
    @Override public void onEnable(){
        saveDefaultConfig();
        getCommand("sbrstory").setExecutor(this);
        Plugin nativePlugin=getServer().getPluginManager().getPlugin("PLCraftFrontier");
        try{if(nativePlugin==null)throw new IllegalStateException("Frontier absent");adapter=new FrontierReadOnly(nativePlugin);}
        catch(ReflectiveOperationException|RuntimeException e){getLogger().warning("Story held: "+e.getClass().getSimpleName()+": "+e.getMessage());adapter=null;}
        enabled=adapter!=null&&getConfig().getBoolean("enabled",false);
        getServer().getPluginManager().registerEvents(this,this);
        getServer().getScheduler().runTaskTimer(this,this::tick,10L,10L);
        getLogger().info("Story layer: "+(enabled?"enabled":"off")+"; chapters="+ALL.size()+"; no native writes");
    }
    @Override public void onDisable(){sessions.clear();opted.clear();enabled=false;}
    @EventHandler public void quit(PlayerQuitEvent e){sessions.remove(e.getPlayer().getUniqueId());opted.remove(e.getPlayer().getUniqueId());}
    @EventHandler public void world(PlayerChangedWorldEvent e){Run r=sessions.remove(e.getPlayer().getUniqueId());if(r!=null)summary(e.getPlayer(),r,false);}
    private void say(Player p,String s){((CommandSender)p).sendMessage(PREFIX+s);}
    private void button(Player p,String label,String cmd){((net.kyori.adventure.audience.Audience)p).sendMessage(Component.text("["+label+"] ",NamedTextColor.GOLD).clickEvent(ClickEvent.runCommand(cmd)));}
    private void summary(Player p,Run r,boolean nativeFinish){say(p,(nativeFinish?"Финальная остановка гонки. ":"Сюжетная сессия завершена. ")+"Целей: "+r.story.passed.size()+"; пропущено: "+r.story.missed.size()+". Рекорды и призы остаются у Frontier.");}
    private void hold(String reason){enabled=false;sessions.clear();opted.clear();getLogger().warning("Story disabled without touching Frontier: "+reason);}
    private void tick(){
        clock+=10;
        if(!enabled)return;
        if(adapter==null||!adapter.plugin.isEnabled()){hold("Native Frontier unavailable");return;}
        for(UUID id:List.copyOf(opted)){
            Player p=getServer().getPlayer(id);if(p==null||!p.isOnline()){sessions.remove(id);opted.remove(id);continue;}
            try{update(p,adapter.read(p));}catch(ReflectiveOperationException|RuntimeException ex){hold(ex.getClass().getSimpleName()+": "+ex.getMessage());return;}
        }
    }
    private void update(Player p,FrontierReadOnly.Native n){
        UUID id=p.getUniqueId();Run r=sessions.get(id);
        if(n==null){if(r!=null){summary(p,r,false);sessions.remove(id);}return;}
        if(r==null||r.identity!=n.identity()){if(r!=null)summary(p,r,false);r=new Run(n.identity());sessions.put(id,r);}
        Location now=p.getLocation();
        if(r.previous==null||r.previous.getWorld()!=now.getWorld()||r.previous.distanceSquared(now)>64){r.speed=0;r.clearVisual();}
        else r.speed=Math.hypot(now.getX()-r.previous.getX(),now.getZ()-r.previous.getZ())/10.0;
        r.previous=now.clone();
        boolean near=n.relic()!=null&&n.relic().getWorld()==now.getWorld()&&n.relic().distanceSquared(now)<=36;
        Snapshot s=new Snapshot(n.stage(),n.cp(),n.mounted(),n.running(),r.speed,near,n.alternative());
        if(r.story.stageChanged(s)){r.clearVisual();Chapter c=StoryCatalog.stage(n.stage());say(p,"§eЭтап "+c.stage()+"/9: "+c.destination());say(p,"§7"+c.source()+". Все мини-цели — адаптация PLCraft.");}
        r.story.observe(s);
        if(n.finishing()&&!r.finishNotified&&n.stage()==9){r.finishNotified=true;summary(p,r,true);}
        if(!s.running()||!s.mounted()){r.clearVisual();return;}
        Mission m=r.story.next(s,clock);
        if(m!=null){r.clearVisual();announce(p,m);}
        Mission active=r.story.active;if(active==null)return;
        if(r.rendered!=active){r.clearVisual();r.rendered=active;}
        Result result=r.story.tick(s,clock);if(result!=Result.NONE){report(p,r,active,result);return;}
        switch(active.kind()){
            case AIM -> {
                if(r.aim==null||r.aim.getWorld()!=now.getWorld()||r.aim.distanceSquared(now)>144)r.aim=target(p,r.story.count);
                marker(p,r.aim,active.id().startsWith("s2_")?Color.FUCHSIA:Color.ORANGE,0.65,8);
            }
            case DODGE -> {
                if(r.danger==null&&clock>=r.nextDanger){r.danger=now.clone().add(0,0.18,0);r.dangerDue=clock+40;say(p,"§cОпасность под тобой! Уйди на 4 блока.");}
                if(r.danger!=null){marker(p,r.danger,Color.RED,3.8,12);if(clock>=r.dangerDue){boolean escaped=r.danger.getWorld()==now.getWorld()&&r.danger.distanceSquared(now)>=16&&r.danger.distanceSquared(now)<=400;r.danger=null;r.nextDanger=clock+10;report(p,r,active,r.story.dodge(escaped,true,clock));}}
            }
            case TIMING -> {
                boolean go=r.story.green(clock);Location l=p.getEyeLocation().add(p.getEyeLocation().getDirection().multiply(4));marker(p,l,go?Color.LIME:Color.WHITE,0.8,8);
                if(clock-r.lastNotice>=40){r.lastNotice=clock;say(p,go?"§aСЕЙЧАС: /sbrstory act":"§7Жди зелёного сигнала...");}
            }
            case RELIC -> {if(n.relic()!=null&&n.relic().getWorld()==now.getWorld()&&n.relic().distanceSquared(now)<400)marker(p,n.relic().clone().add(0,1.3,0),Color.FUCHSIA,0.9,10);}
            default -> {}
        }
    }
    private void announce(Player p,Mission m){say(p,"§e"+m.title()+" §8| "+m.duration()+" сек.");say(p,m.briefing());say(p,"§b"+m.action());switch(m.kind()){
        case CHOICE -> {button(p,"Вариант 1","/sbrstory choose 1");button(p,"Вариант 2","/sbrstory choose 2");}
        case AIM,TIMING,TRADE -> button(p,"Действие","/sbrstory act");
        default -> {}
        }button(p,"Пропустить цель","/sbrstory skip");
    }
    private Location target(Player p,int count){
        Location eyes=p.getEyeLocation();Vector look=eyes.getDirection();
        Vector right=new Vector(-look.getZ(),0,look.getX());if(right.lengthSquared()<0.01)right=new Vector(1,0,0);else right.normalize();
        for(double dist:new double[]{5,3,1.5}){
            Vector offset=look.clone().multiply(dist).add(right.clone().multiply(count%2==0?0.65:-0.65));Location at=eyes.clone().add(offset);
            if(!at.getWorld().isChunkLoaded(at.getBlockX()>>4,at.getBlockZ()>>4))continue;
            if(visible(eyes,at))return at;
        }return null;
    }
    private boolean visible(Location eye,Location point){
        if(point==null||eye.getWorld()!=point.getWorld())return false;
        Vector v=point.toVector().subtract(eye.toVector());double d=v.length();if(d<0.2||d>18)return false;
        Vector ray=v.clone().normalize();
        for(double step=0;step<=d;step+=1){Location check=eye.clone().add(ray.clone().multiply(step));if(!eye.getWorld().isChunkLoaded(check.getBlockX()>>4,check.getBlockZ()>>4))return false;}
        RayTraceResult hit=eye.getWorld().rayTraceBlocks(eye,ray,d,FluidCollisionMode.NEVER,true);
        return hit==null||hit.getHitPosition().distanceSquared(eye.toVector())>=d*d-0.09;
    }
    private boolean aimed(Player p,Location point){
        if(!visible(p.getEyeLocation(),point))return false;
        Vector v=point.toVector().subtract(p.getEyeLocation().toVector()).normalize();return p.getEyeLocation().getDirection().normalize().dot(v)>=0.94;
    }
    private void marker(Player p,Location base,Color c,double radius,int dots){
        if(base==null||p.getWorld()!=base.getWorld()||!p.getWorld().isChunkLoaded(base.getBlockX()>>4,base.getBlockZ()>>4))return;
        Particle.DustOptions dust=new Particle.DustOptions(c,1.0F);
        for(int i=0;i<dots;i++){double a=i*Math.PI*2/dots;p.spawnParticle(Particle.DUST,base.clone().add(Math.cos(a)*radius,0.12,Math.sin(a)*radius),1,0,0,0,0,dust);}
    }
    private void report(Player p,Run r,Mission old,Result result){
        switch(result){
            case PASSED -> {say(p,"§a✓ "+old.success());r.clearVisual();}
            case HIT -> {say(p,"§aЦель: "+r.story.count+"/"+old.required());r.aim=null;}
            case WRONG -> say(p,"§cПока не удалось. Попробуй снова.");
            case EXPIRED -> {say(p,"§7Время цели истекло. Гонка продолжается.");r.clearVisual();}
            case SKIPPED -> {say(p,"§7Цель пропущена. Гонка продолжается.");r.clearVisual();}
            default -> {}
        }
    }
    @Override public boolean onCommand(CommandSender sender,Command command,String label,String[] args){
        String sub=args.length==0?"status":args[0].toLowerCase(Locale.ROOT);
        if(sub.equals("admin")){
            if(!sender.hasPermission("frontier.story.admin")){sender.sendMessage("Нет доступа.");return true;}
            if(args.length==2&&args[1].equals("on")){if(adapter==null||!adapter.plugin.isEnabled()){sender.sendMessage("Не совместимый Frontier 1.1.1; модуль остаётся выключенным.");return true;}enabled=true;getConfig().set("enabled",true);saveConfig();}
            else if(args.length==2&&args[1].equals("off")){enabled=false;sessions.clear();opted.clear();getConfig().set("enabled",false);saveConfig();}
            sender.sendMessage("Story: "+enabled+", compatible="+(adapter!=null)+", participants="+sessions.size());return true;
        }
        if(!(sender instanceof Player p)){sender.sendMessage("/sbrstory admin status|on|off");return true;}
        if(!p.hasPermission("frontier.story.play")){say(p,"Нет доступа.");return true;}
        if(sub.equals("catalog")){for(Chapter c:ALL)say(p,c.stage()+". "+c.destination()+" — "+c.source());return true;}
        if(sub.equals("off")){opted.remove(p.getUniqueId());sessions.remove(p.getUniqueId());say(p,"Сюжет выключен; гонка не изменена.");return true;}
        if(!enabled){say(p,"Сюжетный модуль пока выключен. Обычная /sbr работает без изменений.");return true;}
        if(sub.equals("on")||sub.equals("start")){
            if(opted.size()>=8&&!opted.contains(p.getUniqueId())){say(p,"Все восемь сюжетных мест заняты.");return true;}
            opted.add(p.getUniqueId());say(p,"Сюжет включён до выхода. Обычная гонка: /sbr race или /sbr join. /sbrstory off — без сюжета.");
            if(sub.equals("start"))p.performCommand("sbr race");return true;
        }
        Run r=sessions.get(p.getUniqueId());
        if(r==null||r.story.active==null){say(p,"/sbrstory on | start | catalog | off. Сюжетные цели появятся внутри заезда.");return true;}
        Mission m=r.story.active;
        if(sub.equals("status")){announce(p,m);say(p,"Выполнено: "+r.story.count+"/"+m.required()+"; всего: "+r.story.passed.size());return true;}
        try{
            FrontierReadOnly.Native n=adapter.read(p);
            if(n==null||!n.mounted()||!n.running()||n.identity()!=r.identity||n.stage()!=r.story.stage){say(p,"Действие возможно только на своей лошади в активном этапе.");return true;}
            if(sub.equals("skip")){report(p,r,m,r.story.skip());return true;}
            int choice=0;if(sub.equals("choose")&&args.length==2&&m.kind()==Kind.CHOICE){if(args[1].equals("1"))choice=1;else if(args[1].equals("2"))choice=2;else return true;}
            else if(!sub.equals("act")||m.kind()==Kind.CHOICE)return true;
            report(p,r,m,r.story.action(choice,aimed(p,r.aim),r.speed>=0.05,n.mounted(),clock));
        }catch(ReflectiveOperationException|RuntimeException e){hold(e.getClass().getSimpleName()+": "+e.getMessage());}
        return true;
    }
}

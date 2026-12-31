package ru.plcraft.sbrexpedition;
import java.util.*;
import org.bukkit.*;
import org.bukkit.command.*;
import org.bukkit.entity.*;
import org.bukkit.event.*;
import org.bukkit.event.player.*;
import org.bukkit.plugin.java.JavaPlugin;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.audience.Audience;
import net.kyori.adventure.bossbar.BossBar;
import static ru.plcraft.sbrexpedition.SupplyState.*;

public final class ExpeditionPlugin extends JavaPlugin implements Listener,CommandExecutor {
    NativeRace nativeRace;boolean enabled;long sessionSeed=System.currentTimeMillis()/60000L;
    final Map<UUID,Run> runs=new HashMap<>();final Map<UUID,HorseType> preferences=new HashMap<>();NamespacedKey speedKey;
    static final class Run{
        final Object ride;final SupplyState state;final SpeedLease speed;
        final BossBar bar=BossBar.bossBar(Component.text("SBR"),1,BossBar.Color.BLUE,BossBar.Overlay.PROGRESS);
        Location last;boolean moving=true;String rest;int previousStage;
        Run(Object ride,HorseType type,NamespacedKey key,long seed){this.ride=ride;state=new SupplyState(type,seed);speed=new SpeedLease(key);}
    }
    @Override public void onEnable(){
        saveDefaultConfig();speedKey=new NamespacedKey(this,"condition_speed");
        try{nativeRace=new NativeRace(getServer().getPluginManager().getPlugin("PLCraftFrontier"));}
        catch(Exception e){getLogger().warning("Expedition held: "+e.getMessage());}
        enabled=nativeRace!=null&&getConfig().getBoolean("enabled",false);
        getServer().getPluginManager().registerEvents(this,this);getCommand("sbrgear").setExecutor(this);
        getServer().getScheduler().runTaskTimer(this,this::tick,20,20);
        getLogger().info("Supply layer enabled="+enabled+" native="+(nativeRace!=null)+"; race-only transient state.");
    }
    @Override public void onDisable(){enabled=false;clearAll();}
    @EventHandler public void quit(PlayerQuitEvent e){clear(e.getPlayer());preferences.remove(e.getPlayer().getUniqueId());}
    @EventHandler public void world(PlayerChangedWorldEvent e){clear(e.getPlayer());}
    private void clear(Player p){Run r=runs.remove(p.getUniqueId());if(r!=null){r.speed.clear();((Audience)p).hideBossBar(r.bar);}}
    private void clearAll(){for(UUID id:List.copyOf(runs.keySet())){Player p=Bukkit.getPlayer(id);if(p!=null)clear(p);else{Run r=runs.remove(id);r.speed.clear();}}}
    private void fail(Exception e){enabled=false;clearAll();getLogger().warning("Supply layer held: "+e.getClass().getSimpleName()+": "+e.getMessage());}
    private void tick(){
        if(!enabled)return;
        if(nativeRace==null||!nativeRace.plugin.isEnabled()){fail(new IllegalStateException("Native plugin unavailable"));return;}
        Set<UUID> seen=new HashSet<>();
        try{
            for(Player p:Bukkit.getOnlinePlayers()){
                NativeRace.Info n=nativeRace.read(p);if(n==null){clear(p);continue;}
                seen.add(p.getUniqueId());Run r=runs.get(p.getUniqueId());
                if(r==null||r.ride!=n.identity()){
                    clear(p);r=new Run(n.identity(),preferences.getOrDefault(p.getUniqueId(),HorseType.BALANCED),speedKey,sessionSeed);
                    runs.put(p.getUniqueId(),r);((Audience)p).showBossBar(r.bar);
                    say(p,"Выбрана лошадь "+type(r.state.type)+". /sbrgear – вода, корм, привал и снабжение. Все ресурсы временные, только для гонки.");
                }
                Location now=p.getLocation();SupplyState s=r.state;
                boolean discontinuity=r.last==null||r.last.getWorld()!=now.getWorld()||r.last.distanceSquared(now)>256;
                r.moving=discontinuity||Math.hypot(now.getX()-r.last.getX(),now.getZ()-r.last.getZ())>0.8;
                r.last=now.clone();
                r.rest=near(now,n.rest1())?"1":near(now,n.rest2())?"2":null;
                if(s.stage!=n.stage()){s.stage(n.stage());say(p,"Этап "+s.stage+": "+weather(s.weather)+". На привалах можно восстановить запас.");}
                int events=s.eventsStarted;if(n.mounted()&&n.running())s.observeCheckpoint(n.cp());
                if(events!=s.eventsStarted)say(p,s.event==Weather.SUPPLY?"§eСлух о тайнике: ищи на ближайшем привале после КП2.":"§eДорожное событие: "+weather(s.event)+". Снизь темп, чтобы не ускорять расход запасов.");
                s.second(n.mounted(),n.running(),r.moving,n.sprint(),r.rest!=null,r.rest);
                if(n.mounted()&&n.running())r.speed.apply(n.horse(),s.speedFactor(n.sprint()));else r.speed.clear();
                r.bar.name(Component.text("SBR | корм "+Math.round(s.hunger)+"%  вода "+Math.round(s.water)+"%  выносл. "+n.energy()+"  запасы "+s.feed+"/"+s.bottles));
                r.bar.progress((float)(Math.min(s.hunger,s.water)/100));r.bar.color(Math.min(s.hunger,s.water)<25?BossBar.Color.RED:Math.min(s.hunger,s.water)<45?BossBar.Color.YELLOW:BossBar.Color.BLUE);
                if(n.running()&&s.weatherSeconds>0&&n.mounted())visual(p,now,s.event);
                if(r.rest!=null&&s.cp>=2&&!s.cacheTaken&&s.restSeconds==2){say(p,"§6Найден дорожный тайник: /sbrgear cache. Торговец: /sbrgear buy water|feed.");}
            }
            for(UUID id:List.copyOf(runs.keySet()))if(!seen.contains(id)){Player p=Bukkit.getPlayer(id);if(p!=null)clear(p);else{Run r=runs.remove(id);r.speed.clear();}}
        }catch(Exception e){fail(e);}
    }
    static boolean near(Location a,Location b){
        return a!=null&&b!=null&&a.getWorld()==b.getWorld()&&Math.abs(a.getY()-b.getY())<=6&&Math.hypot(a.getX()-b.getX(),a.getZ()-b.getZ())<=8;
    }
    void visual(Player p,Location l,Weather w){
        Color c=switch(w){case HEAT,DUST->Color.fromRGB(218,167,83);case SNOW,COLD->Color.WHITE;case RAIN,RIVER->Color.AQUA;case FOG->Color.SILVER;case WIND->Color.GRAY;case CITY->Color.ORANGE;case ROCKFALL->Color.MAROON;case SUPPLY->Color.YELLOW;};
        p.spawnParticle(Particle.DUST,l.clone().add(0,1,0),9,1.8,.65,1.8,0,new Particle.DustOptions(c,.85f));
    }
    static String type(HorseType t){return switch(t){case BALANCED->"универсальная";case ENDURANCE->"выносливая";case SPRINT->"спринтерская";};}
    static String weather(Weather w){return switch(w){case HEAT->"жара Сан-Диего";case DUST->"песчаная буря";case SNOW->"горный снег";case RAIN->"ливень";case RIVER->"влажный ветер Миссисипи";case COLD->"холод северных озёр";case FOG->"туман у Геттисберга";case WIND->"прибрежный ветер";case CITY->"пыль городских улиц";case ROCKFALL->"осыпь камней (опасный участок)";case SUPPLY->"слух о провизии";};}
    void say(Player p,String s){((CommandSender)p).sendMessage("§6[SBR снабжение] §r"+s);}
    void status(Player p,Run r){SupplyState s=r.state;say(p,"Лошадь: "+type(s.type)+" | корм "+Math.round(s.hunger)+"% | вода "+Math.round(s.water)+"% | еда "+s.feed+" | фляги "+s.bottles+" | жетоны "+s.tokens+".");
        say(p,"/sbrgear water|feed (остановись), /sbrgear buy water|feed (привал, 2 жетона), /sbrgear cache (привал после КП2).");}
    @Override public boolean onCommand(CommandSender sender,Command cmd,String label,String[] args){
        String sub=args.length==0?"status":args[0].toLowerCase(Locale.ROOT);
        if(sub.equals("admin")){
            if(!sender.hasPermission("frontier.expedition.admin"))return true;
            try{
                if(args.length==2&&args[1].equals("on")){
                    if(nativeRace==null||nativeRace.active()!=0){sender.sendMessage("Нельзя включить режим во время заезда.");return true;}
                    enabled=true;sessionSeed=System.currentTimeMillis()/60000L;getConfig().set("enabled",true);saveConfig();
                }else if(args.length==2&&args[1].equals("off")){enabled=false;clearAll();getConfig().set("enabled",false);saveConfig();}
                sender.sendMessage("Expedition: "+enabled+", compatible="+(nativeRace!=null)+", participants="+runs.size());
            }catch(Exception e){fail(e);}return true;
        }
        if(!(sender instanceof Player p)||!p.hasPermission("frontier.expedition.play"))return true;
        if(!enabled){say(p,"Экспедиционное снабжение выключено; обычная гонка сохранена.");return true;}
        try{
            NativeRace.Info n=nativeRace.read(p);Run r=runs.get(p.getUniqueId());
            if(sub.equals("horse")){
                if(n!=null){say(p,"Лошадь выбирается только до заезда.");return true;}
                if(args.length==2){
                    HorseType t;try{t=HorseType.valueOf(args[1].toUpperCase(Locale.ROOT));}catch(IllegalArgumentException ex){say(p,"balanced | endurance | sprint");return true;}
                    preferences.put(p.getUniqueId(),t);say(p,"Выбрана лошадь: "+type(t)+".");return true;
                }
                say(p,"/sbrgear horse balanced|endurance|sprint — универсальная, экономная, спринтерская.");return true;
            }
            if(r==null||n==null||r.ride!=n.identity()){say(p,"Снабжение работает внутри активного заезда. До него выбери лошадь: /sbrgear horse.");return true;}
            if(sub.equals("status")){status(p,r);return true;}
            if(!n.mounted()||!n.running()){say(p,"Сначала сядь на свою лошадь во время активного этапа.");return true;}
            Location now=p.getLocation();boolean rest=near(now,n.rest1())||near(now,n.rest2());
            // Native mount and fresh position verification prevents consuming/claiming after moving away between ticks.
            boolean moving=r.moving||r.last==null||r.last.getWorld()!=now.getWorld()||r.last.distanceSquared(now)>.64;
            Result result;
            if(sub.equals("water")||sub.equals("feed"))result=r.state.consume(sub.equals("water")?Supply.WATER:Supply.FEED,moving);
            else if(sub.equals("buy")&&args.length==2&&Set.of("water","feed").contains(args[1]))result=r.state.trade(args[1].equals("water")?Supply.WATER:Supply.FEED,rest,moving);
            else if(sub.equals("cache"))result=r.state.cache(rest,moving);
            else{status(p,r);return true;}
            say(p,switch(result){case OK->"§aДействие выполнено. Ресурсы только в этой гонке.";case NOT_REST->"Нужен настоящий привал после остановки.";case EMPTY->"Недостаточно запасов или жетонов.";case FULL->"Запас уже полный.";case COOLDOWN->"Подожди 5 секунд.";case USED->"Тайник этого этапа уже открыт.";case TOO_FAST->"Остановись.";} );
        }catch(Exception e){fail(e);}
        return true;
    }
}

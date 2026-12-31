package ru.plcraft.sbrstory;
import java.util.*;
import static ru.plcraft.sbrstory.StoryCatalog.*;

/** Deterministic, in-memory per-race state; does not write or grant items, XP or race records. */
public final class StoryProgress {
    public record Snapshot(int stage,int cp,boolean mounted,boolean running, double speed, boolean relicNear, boolean alternative) {}
    public enum Result { NONE, HIT, WRONG, PASSED, EXPIRED, SKIPPED, EARLY }
    public int stage=0, cp=0;
    public final Set<String> passed=new LinkedHashSet<>(), missed=new LinkedHashSet<>();
    public Mission active;
    public long started, lastAction=-1000, lastCycle=-1;
    public int count, stableSamples;
    public boolean relicSeen, routeSeen, alternative;
    public boolean stageChanged(Snapshot s){
        if(s.stage()==stage)return false;
        if(stage>0){for(Mission m:StoryCatalog.stage(stage).missions())if(!passed.contains(m.id()))missed.add(m.id());}
        stage=s.stage();cp=s.cp();active=null;count=0;stableSamples=0;relicSeen=false;routeSeen=false;alternative=false;return true;
    }
    public Mission next(Snapshot s,long now){
        if(!s.running()||!s.mounted()||stage<1||stage>9||active!=null)return null;
        for(Mission m:StoryCatalog.stage(stage).missions()){
            if(m.cp()<=s.cp()&&!passed.contains(m.id())&&!missed.contains(m.id())){
                active=m;started=now;lastAction=-1000;lastCycle=-1;stableSamples=count=0;return active;
            }
        }return null;
    }
    public void observe(Snapshot s){
        cp=s.cp();if(s.stage()==stage&&s.running()&&s.mounted()){
            relicSeen|=s.relicNear();if(s.cp()>=3){routeSeen=true;alternative=s.alternative();}
        }
    }
    private Result finish(Result r){if(active!=null){if(r==Result.PASSED)passed.add(active.id());else missed.add(active.id());active=null;}return r;}
    public Result skip(){return active==null?Result.NONE:finish(Result.SKIPPED);}
    private Result hit(){count++;return count>=active.required()?finish(Result.PASSED):Result.HIT;}
    public Result tick(Snapshot s,long now){
        if(active==null)return Result.NONE;
        if(now-started>=active.duration()*20L)return finish(Result.EXPIRED);
        if(!s.mounted()||!s.running()||s.stage()!=stage){stableSamples=0;return Result.NONE;}
        return switch(active.kind()) {
            case RELIC -> relicSeen?hit():Result.NONE;
            case ROUTE -> routeSeen?hit():Result.NONE;
            case REST, RIDE -> {
                boolean ok=Double.isFinite(s.speed())&&(active.kind()==Kind.REST?s.speed()<=0.035:s.speed()>=0.05&&s.speed()<=0.65);
                stableSamples=ok?stableSamples+1:0;
                if(stableSamples>=active.required()*2){count=active.required()-1;yield hit();}yield Result.NONE;
            }
            default -> Result.NONE;
        };
    }
    /** A dodge is only counted when the native session remains active and a telegraph actually resolves. */
    public Result dodge(boolean escaped,boolean valid,long now){
        if(active==null||active.kind()!=Kind.DODGE||!valid||now-started>=active.duration()*20L)return Result.NONE;
        return escaped?hit():Result.WRONG;
    }
    public Result gate(boolean reached,boolean valid,long now){
        if(active==null||active.kind()!=Kind.GATE||!valid||now-started>=active.duration()*20L)return Result.NONE;
        return reached?hit():Result.NONE;
    }
    public Result encounterResult(Encounter.Outcome outcome){
        if(active==null||active.kind()!=Kind.ENCOUNTER)return Result.NONE;
        return switch(outcome){
            case HIT -> {count++;yield Result.HIT;}
            case WON -> {count=active.required();yield finish(Result.PASSED);}
            case FAILED -> finish(Result.EXPIRED);
            case BLOCKED,LOST_GUARD -> Result.WRONG;
            default -> Result.NONE;
        };
    }
    public int phase(long now){return (int)Math.floorMod(now-started,120);}
    public boolean green(long now){return phase(now)>=80;}
    public Result action(int choice,boolean aimed,boolean moving,boolean mounted,long now){
        if(active==null||!mounted||now-started>=active.duration()*20L)return Result.NONE;
        if(now-lastAction<12)return Result.EARLY;
        lastAction=now;
        switch(active.kind()){
            case AIM: return aimed?hit():Result.WRONG;
            case CHOICE: return choice==active.correctChoice()?hit():Result.WRONG;
            case TRADE: return hit();
            case TIMING:
                long cycle=(now-started)/120;
                if(!green(now)||cycle==lastCycle||(active.id().equals("s8_golden")&&!moving))return Result.WRONG;
                lastCycle=cycle;return hit();
            default:return Result.NONE;
        }
    }
}

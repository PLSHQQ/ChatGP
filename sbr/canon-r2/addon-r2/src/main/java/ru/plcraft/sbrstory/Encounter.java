package ru.plcraft.sbrstory;

import java.util.Map;

/** Encounter-local simulation, never mutates native HP, inventory, speed or race score. */
final class Encounter {
    enum Pattern { MAGNET, TRAP, RAPTOR, REWIND, SOUND, ROTATION, PARALLEL, LOVE_TRAIN, TIME_STOP }
    enum Phase { WINDUP, OPEN, RECOVERY, FAILED, WON }
    enum Outcome { NONE, HIT, BLOCKED, LOST_GUARD, WON, FAILED }
    record Profile(String name, Pattern pattern, int hp, int windup, int opening, int recover, double escape, boolean movingHit) {}
    static final Map<String,Profile> PROFILES=Map.of(
        "s2_magnet", new Profile("Семья Бум-Бум",Pattern.MAGNET,3,40,50,15,3.5,false),
        "s2_oye", new Profile("Ойекомова",Pattern.TRAP,2,30,45,15,4.0,false),
        "s3_diego", new Profile("Динозавры Фердинанда",Pattern.RAPTOR,3,30,40,15,3.0,false),
        "s4_ringo", new Profile("Ринго Роудэгейн",Pattern.REWIND,2,80,40,0,0,false),
        "s5_soundwave", new Profile("Сэндмен",Pattern.SOUND,3,40,40,15,3.5,false),
        "s6_weka", new Profile("Векапипо",Pattern.ROTATION,3,40,35,20,3.5,false),
        "s7_d4c", new Profile("Фанни Валентайн / D4C",Pattern.PARALLEL,2,40,35,20,3.0,false),
        "s8_love", new Profile("D4C: Love Train",Pattern.LOVE_TRAIN,3,60,40,20,3.0,true),
        "s9_world", new Profile("Альтернативный Диего",Pattern.TIME_STOP,2,80,40,15,0,false)
    );
    final Profile p; int hp,guard=3,cycle; long began,cycleStarted,lastHit=-1000; Phase phase=Phase.WINDUP;
    boolean escaped;
    Encounter(Profile p,long now){this.p=p;hp=p.hp();began=cycleStarted=now;}
    boolean needsDodge(){return p.escape()>0;}
    Outcome tick(long now, double distance, boolean valid){
        if(!valid||phase==Phase.WON||phase==Phase.FAILED)return Outcome.NONE;
        long elapsed=now-began;
        switch(phase){
            case WINDUP:
                if(elapsed>=p.windup()){
                    escaped=!needsDodge()||(Double.isFinite(distance)&&distance>=p.escape()&&distance<=20);
                    if(!escaped){guard--;if(guard==0){phase=Phase.FAILED;return Outcome.FAILED;}phase=Phase.RECOVERY;began=now;return Outcome.LOST_GUARD;}
                    phase=Phase.OPEN;began=now;
                }break;
            case OPEN:
                if(elapsed>=p.opening()){phase=Phase.RECOVERY;began=now;}break;
            case RECOVERY:
                if(elapsed>=p.recover()&&(p.pattern()!=Pattern.REWIND||now-cycleStarted>=120)){cycle++;phase=Phase.WINDUP;began=cycleStarted=now;escaped=false;}break;
            default:break;
        }
        return Outcome.NONE;
    }
    Outcome attack(long now,boolean aimed,boolean moving,boolean valid){
        if(!valid||phase==Phase.WON||phase==Phase.FAILED)return Outcome.NONE;
        if(now-lastHit<12)return Outcome.NONE;
        lastHit=now;
        if(phase!=Phase.OPEN||now-began>=p.opening()||!aimed||(p.movingHit()&&!moving))return Outcome.BLOCKED;
        if(--hp==0){phase=Phase.WON;return Outcome.WON;}
        phase=Phase.RECOVERY;began=now;return Outcome.HIT;
    }
}

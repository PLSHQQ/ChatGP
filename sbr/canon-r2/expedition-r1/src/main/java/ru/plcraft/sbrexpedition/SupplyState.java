package ru.plcraft.sbrexpedition;
import java.util.*;
final class SupplyState {
    enum HorseType { BALANCED(.98,1), ENDURANCE(.95,.75), SPRINT(.97,1.25);
        final double speed,drain;HorseType(double speed,double drain){this.speed=speed;this.drain=drain;}
    }
    enum Weather { HEAT, DUST, SNOW, RAIN, RIVER, COLD, FOG, WIND, CITY, ROCKFALL, SUPPLY }
    enum Supply { WATER, FEED }
    enum Result { OK, NOT_REST, EMPTY, FULL, COOLDOWN, USED, TOO_FAST }
    final HorseType type;final long seed;
    double hunger=100,water=100;int bottles=2,feed=2,tokens;
    int stage,cp,restSeconds,weatherSeconds,eventsStarted;
    long tick,lastUse=-1000;boolean weatherStarted,cacheTaken,restStocked;
    Weather weather,event;
    final Set<String> checkpoints=new HashSet<>(),restStations=new HashSet<>();
    SupplyState(HorseType type){this(type,0x534252L);}
    SupplyState(HorseType type,long seed){this.type=type;this.seed=seed;}
    void stage(int n){
        if(n==stage)return;
        stage=n;cp=0;restSeconds=weatherSeconds=eventsStarted=0;weatherStarted=cacheTaken=restStocked=false;event=null;
        weather=switch(n){case 1->Weather.HEAT;case 2->Weather.DUST;case 3->Weather.SNOW;case 4->Weather.RAIN;case 5->Weather.RIVER;case 6->Weather.COLD;case 7->Weather.FOG;case 8->Weather.WIND;default->Weather.CITY;};
    }
    void observeCheckpoint(int n){
        if(n<=0||n>5)return;
        for(int i=cp+1;i<=n;i++)if(checkpoints.add(stage+":"+i))tokens=Math.min(12,tokens+1);
        cp=Math.max(cp,n);
        // Common seed for an enabled session: both branches/riders see the same variant and rules.
        if(cp>=1&&eventsStarted==0){startEvent(1);}
        else if(cp>=3&&eventsStarted==1&&weatherSeconds==0){startEvent(3);}
    }
    void startEvent(int point){
        eventsStarted++;weatherStarted=true;
        int r=new Random(seed+stage*7919L+point*997L).nextInt(3);
        event=r==0?weather:r==1?(stage==2||stage==3||stage==4?Weather.ROCKFALL:Weather.WIND):Weather.SUPPLY;
        weatherSeconds=event==Weather.SUPPLY?9:14;
    }
    void second(boolean mounted,boolean running,boolean moving,boolean sprint,boolean rest,String station){
        tick++;
        if(!mounted||!running){restSeconds=0;return;}
        if(moving){
            restSeconds=0;double exert=sprint?2.1:1.0;
            double extra=(weather==Weather.HEAT||weather==Weather.DUST)?1.50:1;
            double storm=weatherSeconds>0&&event!=Weather.SUPPLY&&sprint?1.3:1;
            hunger=clamp(hunger-.30*type.drain*exert*storm);
            water=clamp(water-.40*type.drain*exert*extra*storm);
        }else if(rest){restSeconds++;
            if(restSeconds>=2){hunger=clamp(hunger+1.0);water=clamp(water+1.5);}
            if(restSeconds>=3&&station!=null&&restStations.add(stage+":"+station)){bottles=Math.min(4,bottles+1);feed=Math.min(4,feed+1);}
        }else restSeconds=0;
        if(weatherSeconds>0)weatherSeconds--;
    }
    double speedFactor(boolean sprint){
        double condition=Math.min(hunger,water);
        double base=sprint&&type==HorseType.SPRINT?1.0:type.speed;
        double penalty=condition<12?.20:condition<25?.13:condition<45?.06:0;
        if(weatherSeconds>0&&event!=Weather.SUPPLY&&sprint)penalty+=event==Weather.ROCKFALL?.05:.035;
        return Math.max(.76,Math.min(1,base-penalty));
    }
    Result consume(Supply s,boolean moving){
        if(moving)return Result.TOO_FAST;if(tick-lastUse<5)return Result.COOLDOWN;
        if(s==Supply.WATER){if(bottles==0)return Result.EMPTY;if(water>=98)return Result.FULL;bottles--;water=clamp(water+34);}
        else{if(feed==0)return Result.EMPTY;if(hunger>=98)return Result.FULL;feed--;hunger=clamp(hunger+28);}
        lastUse=tick;return Result.OK;
    }
    Result trade(Supply s,boolean rest,boolean moving){
        if(moving||!rest||restSeconds<2)return Result.NOT_REST;
        if(tokens<2)return Result.EMPTY;
        if(s==Supply.WATER){if(bottles>=4)return Result.FULL;bottles++;}else{if(feed>=4)return Result.FULL;feed++;}
        tokens-=2;return Result.OK;
    }
    Result cache(boolean rest,boolean moving){
        if(moving||!rest||restSeconds<2||cp<2)return Result.NOT_REST;
        if(cacheTaken)return Result.USED;
        if(bottles>=4&&feed>=4&&tokens>=12)return Result.FULL;
        cacheTaken=true;
        // The event's seeded reward is shared, no player-specific luck or real objects.
        int roll=new Random(seed+stage*7919L).nextInt(3);
        if(roll==0&&bottles<4)bottles++;else if(roll==1&&feed<4)feed++;else tokens=Math.min(12,tokens+1);
        return Result.OK;
    }
    static double clamp(double x){return Math.max(0,Math.min(100,x));}
}

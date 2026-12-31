package ru.plcraft.sbrexpedition;
import static ru.plcraft.sbrexpedition.SupplyState.*;
public final class SupplyTest {
    static int checks;static void ok(boolean v,String s){if(!v)throw new AssertionError(s);checks++;}
    public static void main(String[] args){
        SupplyState a=new SupplyState(HorseType.BALANCED,72);
        a.stage(1);a.observeCheckpoint(1);ok(a.tokens==1&&a.eventsStarted==1,"first checkpoint");
        Weather e=a.event;a.observeCheckpoint(1);ok(a.tokens==1&&a.event==e,"no duplicate event or tokens");
        SupplyState b=new SupplyState(HorseType.BALANCED,72);b.stage(1);b.observeCheckpoint(1);ok(b.event==a.event,"same event across riders");
        for(int i=0;i<20;i++)a.second(true,true,true,true,false,null);
        ok(a.water<100&&a.hunger<100&&a.weatherSeconds==0,"drain and event expiry");
        a.observeCheckpoint(3);ok(a.tokens==3&&a.eventsStarted==2,"second event and skipped samples accounted");
        ok(a.cache(false,false)==Result.NOT_REST,"cache needs physical rest");
        ok(a.consume(Supply.WATER,true)==Result.TOO_FAST,"no moving consumption");
        for(int i=0;i<3;i++)a.second(true,true,false,false,true,"1");
        ok(a.bottles==3&&a.feed==3,"rest stock once");
        ok(a.cache(true,false)==Result.OK&&a.cache(true,false)==Result.USED,"cache once");
        int before=a.tokens;ok(a.trade(Supply.FEED,false,false)==Result.NOT_REST&&a.tokens==before,"no off-route trade");
        for(int i=0;i<20;i++)a.second(true,true,false,false,true,"1");
        ok(a.restStations.size()==1,"no repeated stock");
        a.water=10;a.hunger=10;a.bottles=2;a.feed=2;ok(a.consume(Supply.WATER,false)==Result.OK&&a.water==44&&a.bottles==1,"water");
        ok(a.consume(Supply.FEED,false)==Result.COOLDOWN,"shared cooldown");
        for(int i=0;i<5;i++)a.second(true,true,false,false,false,null);
        ok(a.consume(Supply.FEED,false)==Result.OK&&a.hunger==38&&a.feed==1,"feed");
        double water=a.water;a.second(false,true,true,true,true,"1");ok(a.water==water,"dismount no drain");
        a.stage(2);ok(a.water==water&&a.bottles==1&&!a.cacheTaken&&a.eventsStarted==0,"carry supplies, reset stage event");
        for(HorseType t:HorseType.values()){
            SupplyState s=new SupplyState(t,72);for(int stage=1;stage<=9;stage++){
                s.stage(stage);s.observeCheckpoint(1);
                for(int k=0;k<200;k++){s.second(true,true,true,(k%2==0),false,null);ok(s.water>=0&&s.water<=100&&s.hunger>=0&&s.hunger<=100,"bounded condition");ok(s.speedFactor(true)>=.76&&s.speedFactor(false)<=1,"bounded multiplier");}
                s.observeCheckpoint(3);ok(s.eventsStarted==2,"per-stage second event");
                for(int k=0;k<12;k++)s.second(true,true,false,false,true,"1");
                ok(s.restStations.contains(stage+":1"),"stage rest once");
            }
        }
        SupplyState end=new SupplyState(HorseType.ENDURANCE),spr=new SupplyState(HorseType.SPRINT);end.stage(2);spr.stage(2);
        for(int i=0;i<40;i++){end.second(true,true,true,true,false,null);spr.second(true,true,true,true,false,null);}
        ok(end.water>spr.water,"endurance economy");ok(new SupplyState(HorseType.SPRINT).speedFactor(true)>new SupplyState(HorseType.ENDURANCE).speedFactor(true),"sprinter faster before fatigue");
        System.out.println("PASS "+checks+" deterministic supply/weather/lease-policy checks.");
    }
}

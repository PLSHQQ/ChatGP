package ru.plcraft.sbrstory;
import java.util.*;
import static ru.plcraft.sbrstory.StoryCatalog.*;
import static ru.plcraft.sbrstory.StoryProgress.*;
public final class StoryTest {
    static int checks;
    static void ok(boolean b,String label){if(!b)throw new AssertionError(label);checks++;}
    static Snapshot s(int stage,int cp,boolean mounted,boolean running,double speed,boolean relic,boolean alt){return new Snapshot(stage,cp,mounted,running,speed,relic,alt);}
    public static void main(String[] args){
        ok(ALL.size()==9,"nine stages");Set<String> ids=new HashSet<>();int total=0;
        for(Chapter c:ALL){ok(c.stage()==ALL.indexOf(c)+1,"ordered stage");ok(c.source().startsWith(c.stage()<=3?"ANIME-CANON":"CANON"),"canon label");int prev=-1;
            for(Mission m:c.missions()){total++;ok(ids.add(m.id()),"unique "+m.id());ok(m.cp()>=prev&&m.cp()<=4,"ordered cp "+m.id());prev=m.cp();ok(m.duration()>0&&m.duration()<=120,"bounded");ok(m.required()>0&&m.required()<=5,"bounded required");ok(m.kind()!=Kind.CHOICE||m.correctChoice()==1||m.correctChoice()==2,"choice valid");}
        }
        StoryProgress whole=new StoryProgress(); long now=0;
        for(Chapter c:ALL){Snapshot base=s(c.stage(),0,true,true,0.2,false,false);ok(whole.stageChanged(base),"stage initial "+c.stage());whole.observe(base);
            for(Mission m:c.missions()){
                Snapshot x=s(c.stage(),Math.max(m.cp(),m.kind()==Kind.ROUTE?3:0),true,true,m.kind()==Kind.REST?0:0.2,m.kind()==Kind.RELIC,true);whole.observe(x);
                ok(whole.next(x,now)==m,"mission sequence "+m.id());
                ok(whole.action(1,true,true,false,now)==Result.NONE,"dismount can't act");
                switch(m.kind()){
                    case ENCOUNTER -> {
                        Encounter f=new Encounter(Encounter.PROFILES.get(m.id()),now);
                        ok(f.p.hp()==m.required(),"encounter hp matches");
                        for(int k=0;k<m.required();k++){
                            now+=f.p.windup();ok(f.tick(now,5,true)==Encounter.Outcome.NONE,"telegraph resolves");
                            ok(f.phase==Encounter.Phase.OPEN,"real opening");
                            Encounter.Outcome out=f.attack(now,true,true,true);
                            ok(out==(k==m.required()-1?Encounter.Outcome.WON:Encounter.Outcome.HIT),"combat hit");
                            Result result=whole.encounterResult(out);ok(result==(k==m.required()-1?Result.PASSED:Result.HIT),"encounter story progress");
                            if(k<m.required()-1){now+=f.p.pattern()==Encounter.Pattern.REWIND?40:Math.max(12,f.p.recover());f.tick(now,0,true);}
                        }
                    }
                    case AIM,TRADE,CHOICE -> {for(int k=0;k<m.required();k++){now+=20;Result rr=whole.action(m.correctChoice(),true,true,true,now);ok(rr==(k==m.required()-1?Result.PASSED:Result.HIT),"act "+m.id());}}
                    case DODGE -> {ok(whole.dodge(false,true,now)==Result.WRONG,"danger failure");ok(whole.dodge(true,false,now)==Result.NONE,"invalid dodge");for(int k=0;k<m.required();k++){now+=40;ok(whole.dodge(true,true,now)==(k==m.required()-1?Result.PASSED:Result.HIT),"dodge "+m.id());}}
                    case REST,RIDE -> {for(int k=0;k<m.required()*2;k++){now+=10;ok(whole.tick(x,now)==(k==m.required()*2-1?Result.PASSED:Result.NONE),"speed "+m.id());}}
                    case GATE -> {
                        ok(whole.gate(true,false,now)==Result.NONE,"gate requires valid ride");
                        ok(whole.gate(false,true,now)==Result.NONE,"gate needs movement");
                        for(int k=0;k<m.required();k++){now+=20;ok(whole.gate(true,true,now)==(k==m.required()-1?Result.PASSED:Result.HIT),"gate "+m.id());}
                    }
                    case ROUTE,RELIC -> {now+=10;ok(whole.tick(x,now)==Result.PASSED,"native evidence "+m.id());}
                    case TIMING -> {long start=now;ok(whole.action(0,true,true,true,start)==Result.WRONG,"early timing");for(int k=0;k<m.required();k++){now=start+k*120+90;ok(whole.action(0,true,true,true,now)==(k==m.required()-1?Result.PASSED:Result.HIT),"timing "+m.id());if(k<m.required()-1)ok(whole.action(0,true,true,true,now+15)==Result.WRONG,"one hit per phase");}}
                }
                ok(whole.passed.contains(m.id()),"mission recorded");ok(whole.active==null,"cleared");now+=10;
            }
        }
        ok(whole.passed.size()==total&&whole.missed.isEmpty(),"full story simulated");
        StoryProgress p=new StoryProgress();Snapshot x=s(1,0,true,true,0,false,false);p.stageChanged(x);p.observe(x);p.next(x,0);
        ok(p.action(0,false,true,true,20)==Result.WRONG,"miss aim");ok(p.action(0,true,true,true,21)==Result.EARLY,"debounce");ok(p.tick(x,1000)==Result.EXPIRED,"expiry");ok(p.missed.contains("s1_spin"),"expiry recorded");
        p.stageChanged(s(2,0,true,true,0,false,false));ok(p.missed.contains("s1_forest")&&p.missed.contains("s1_rules"),"stage advancement marks incomplete");
        p.observe(s(2,0,false,true,0,false,false));ok(p.next(s(2,0,false,true,0,false,false),1100)==null,"no dismounted start");
        p.next(s(2,0,true,true,0,false,false),1100);ok(p.skip()==Result.SKIPPED,"skip not pass");
        StoryProgress independent=new StoryProgress();ok(independent.passed.isEmpty()&&independent.missed.isEmpty(),"independent player state");
        CorpseJournal journal=new CorpseJournal();
        ok(journal.observe(Set.of("s6_truth")).isEmpty(),"no premature right arm/ears");
        ok(journal.observe(Set.of("s6_truth","s6_trade")).size()==2,"two categories from Sugar Mountain");
        ok(journal.observe(Set.of("s6_truth","s6_trade")).isEmpty(),"no duplicate evidence");
        ok(journal.observe(whole.passed).size()==7&&journal.complete(),"nine categories");
        ok(new CorpseJournal().evidence.isEmpty(),"independent race");
        for(Encounter.Profile prof:Encounter.PROFILES.values()){
            Encounter f=new Encounter(prof,0);
            ok(f.attack(0,true,true,true)==Encounter.Outcome.BLOCKED,"blocked while protected");
            ok(f.tick(prof.windup(),5,false)==Encounter.Outcome.NONE&&f.phase==Encounter.Phase.WINDUP,"inactive doesn't advance");
            f.tick(prof.windup(),5,true);ok(f.phase==Encounter.Phase.OPEN,"opening");
            long t=prof.windup()+12;
            ok(f.attack(t,false,true,true)==Encounter.Outcome.BLOCKED,"aim required");
            ok(f.attack(t+1,true,true,true)==Encounter.Outcome.NONE,"attack debounce");
            if(prof.movingHit())ok(f.attack(t+12,true,false,true)==Encounter.Outcome.BLOCKED,"golden spin requires ride movement");
            Encounter expired=new Encounter(prof,0);expired.tick(prof.windup(),5,true);
            ok(expired.attack(prof.windup()+prof.opening(),true,true,true)==Encounter.Outcome.BLOCKED,"no hits after window");
            if(prof.escape()>0){Encounter g=new Encounter(prof,0);long tt=0;
                for(int k=0;k<3;k++){tt+=prof.windup();Encounter.Outcome o=g.tick(tt,0,true);ok(o==(k==2?Encounter.Outcome.FAILED:Encounter.Outcome.LOST_GUARD),"guard mechanic");if(k<2){tt+=Math.max(1,prof.recover());g.tick(tt,0,true);}}
                ok(g.phase==Encounter.Phase.FAILED,"finite guard");
            }
        }
        System.out.println("PASS "+checks+" checks; "+total+" missions / nine stages; pure simulation only.");
    }
}

package ru.plcraft.sbrstory;
import java.util.*;
/** Narrative evidence only: the player learns where/how each canon category appears.
 * Does not claim possession, give an item, unlock a permanent Stand, or mutate the native race. */
final class CorpseJournal {
    enum Part {
        LEFT_ARM("Левая рука","Аризона, Ладонь Дьявола (аниме, 7–8)"),
        EYES("Оба глаза (одна категория)","Скалистые горы (аниме, 11–12)"),
        HEART("Сердце","Валентайн, раскрытие в гл. 28; история гл. 67"),
        SPINE("Позвоночник","Блэкмор, гл. 36–39"),
        RIGHT_ARM("Правая рука","Sugar Mountain, гл. 45–48"),
        EARS("Оба уха (одна категория)","Sugar Mountain, гл. 45–48"),
        LEGS("Обе ноги (одна категория)","Волк / Векапипо, гл. 54"),
        TORSO("Туловище","Эйксель РО в Геттисберге, гл. 56"),
        HEAD("Голова","Люси Стил, гл. 62");
        final String label,source;
        Part(String label,String source){this.label=label;this.source=source;}
    }
    final EnumSet<Part> evidence=EnumSet.noneOf(Part.class);
    List<Part> observe(Set<String> passed){
        List<Part> fresh=new ArrayList<>();
        for(Part k:Part.values()){
            boolean ok=switch(k){
                case LEFT_ARM -> passed.contains("s2_arm");
                case EYES -> passed.contains("s3_eye");
                case HEART -> passed.contains("s3_heart");
                case SPINE -> passed.containsAll(Set.of("s4_spine","s4_rain"));
                case RIGHT_ARM,EARS -> passed.containsAll(Set.of("s6_truth","s6_trade"));
                case LEGS -> passed.contains("s6_weka");
                case TORSO -> passed.contains("s7_torso");
                case HEAD -> passed.contains("s7_head");
            };
            if(ok&&evidence.add(k))fresh.add(k);
        }return fresh;
    }
    boolean complete(){return evidence.size()==Part.values().length;}
}

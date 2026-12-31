package ru.plcraft.sbrexpedition;
import org.bukkit.NamespacedKey;
import org.bukkit.attribute.*;
import org.bukkit.entity.Horse;

final class SpeedLease {
    final NamespacedKey key;
    Horse current;double applied=1;
    SpeedLease(NamespacedKey key){this.key=key;}
    void apply(Horse h,double factor){
        if(h==null||!h.isValid()){clear();return;}
        if(current!=h){clear();current=h;}
        if(!Double.isFinite(factor)||factor<.75||factor>1){clear();return;}
        AttributeInstance a=h.getAttribute(Attribute.MOVEMENT_SPEED);
        if(a==null){clear();return;}
        if(Math.abs(factor-applied)<.0001&&((factor==1&&a.getModifier(key)==null)||(factor!=1&&a.getModifier(key)!=null)))return;
        a.removeModifier(key);
        if(factor<1)a.addTransientModifier(new AttributeModifier(key,factor-1,AttributeModifier.Operation.MULTIPLY_SCALAR_1));
        applied=factor;
    }
    void clear(){if(current!=null&&current.isValid()){AttributeInstance a=current.getAttribute(Attribute.MOVEMENT_SPEED);if(a!=null)a.removeModifier(key);}current=null;applied=1;}
}

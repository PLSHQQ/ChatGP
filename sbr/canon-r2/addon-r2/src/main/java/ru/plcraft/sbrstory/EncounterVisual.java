package ru.plcraft.sbrstory;

import java.util.*;
import org.bukkit.*;
import org.bukkit.entity.*;
import org.bukkit.plugin.Plugin;
import org.bukkit.util.Transformation;
import org.joml.AxisAngle4f;
import org.joml.Vector3f;
import net.kyori.adventure.text.Component;

/** Real private display entities, no physical collisions, no Damageable entity or actual combat damage. */
final class EncounterVisual {
    private final List<Display> parts=new ArrayList<>();
    Location target;
    static Material[] palette(Encounter.Pattern p){
        return switch(p){
            case MAGNET -> new Material[]{Material.IRON_BLOCK,Material.RED_TERRACOTTA,Material.BLACK_CONCRETE};
            case TRAP -> new Material[]{Material.COPPER_BLOCK,Material.ORANGE_TERRACOTTA,Material.DARK_OAK_PLANKS};
            case RAPTOR -> new Material[]{Material.GREEN_TERRACOTTA,Material.MOSS_BLOCK,Material.GREEN_CONCRETE};
            case REWIND -> new Material[]{Material.BROWN_TERRACOTTA,Material.WHITE_TERRACOTTA,Material.GRAY_CONCRETE};
            case SOUND -> new Material[]{Material.CYAN_TERRACOTTA,Material.COPPER_BLOCK,Material.BLUE_TERRACOTTA};
            case ROTATION -> new Material[]{Material.RAW_IRON_BLOCK,Material.YELLOW_TERRACOTTA,Material.BROWN_CONCRETE};
            case PARALLEL,LOVE_TRAIN -> new Material[]{Material.PURPUR_BLOCK,Material.PINK_CONCRETE,Material.GOLD_BLOCK};
            case TIME_STOP -> new Material[]{Material.GOLD_BLOCK,Material.YELLOW_TERRACOTTA,Material.LIME_CONCRETE};
        };
    }
    private void block(Player p,Plugin owner,Location loc,Material mat,float x,float y,float z,float w,float h,float d){
        BlockDisplay e=loc.getWorld().spawn(loc,BlockDisplay.class,b->{
            b.setPersistent(false);b.setVisibleByDefault(false);b.setGravity(false);b.setInvulnerable(true);
            b.setBlock(mat.createBlockData());b.setTransformation(new Transformation(new Vector3f(x,y,z),new AxisAngle4f(),new Vector3f(w,h,d),new AxisAngle4f()));
        }); parts.add(e);p.showEntity(owner,e);
    }
    boolean loaded(Location l){return l!=null&&l.getWorld()!=null&&l.getWorld().isChunkLoaded(l.getBlockX()>>4,l.getBlockZ()>>4);}
    void draw(Player p,Plugin owner,Location center,Encounter e){
        if(!loaded(center)||center.getWorld()!=p.getWorld()){clear();return;}
        Location base=center.clone().add(0,-0.7,0);
        if(parts.isEmpty()||parts.stream().anyMatch(x->!x.isValid())){
            clear();Material[] m=palette(e.p.pattern());
            // purpose-built, abstract silhouettes; not a canon skin or a physical hitbox
            if(e.p.pattern()==Encounter.Pattern.RAPTOR){
                block(p,owner,base,m[0],-.45f,.15f,-.5f,.9f,.52f,1.2f);
                block(p,owner,base,m[1],-.25f,.52f,.50f,.5f,.41f,.55f);
                block(p,owner,base,m[2],-.13f,.25f,-1.15f,.26f,.26f,.75f);
                block(p,owner,base,m[0],-.4f,-.38f,-.1f,.23f,.65f,.23f);
                block(p,owner,base,m[0],.15f,-.38f,-.1f,.23f,.65f,.23f);
            } else{
                block(p,owner,base,m[0],-.34f,-.1f,-.22f,.68f,1.05f,.44f);
                block(p,owner,base,m[1],-.25f,.96f,-.25f,.5f,.5f,.5f);
                block(p,owner,base,m[2],-.58f,.08f,-.18f,.22f,.76f,.35f);
                block(p,owner,base,m[2],.36f,.08f,-.18f,.22f,.76f,.35f);
            }
            TextDisplay label=base.getWorld().spawn(base,TextDisplay.class,b->{
                b.setPersistent(false);b.setVisibleByDefault(false);b.setGravity(false);b.setInvulnerable(true);
                b.setBillboard(Display.Billboard.CENTER);b.setSeeThrough(false);b.setTextOpacity((byte)255);
                b.setTransformation(new Transformation(new Vector3f(0,1.85f,0),new AxisAngle4f(),new Vector3f(.75f,.75f,.75f),new AxisAngle4f()));
            });parts.add(label);p.showEntity(owner,label);
        }
        for(Display part:parts)if(part.isValid())part.teleport(base);
        if(parts.get(parts.size()-1) instanceof TextDisplay t)t.text(Component.text(e.p.name()+"  ❤ "+e.hp+" | "+(e.phase==Encounter.Phase.OPEN?"ОТКРЫТ":"ЗАЩИТА")));
        target=center.clone();
    }
    void clear(){for(Display e:parts)if(e.isValid())e.remove();parts.clear();target=null;}
}

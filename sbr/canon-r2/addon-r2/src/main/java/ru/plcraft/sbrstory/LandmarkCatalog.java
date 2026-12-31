package ru.plcraft.sbrstory;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import org.bukkit.Location;
record LandmarkCatalog(int stage,String id,String name,int x,int y,int z){
    static List<LandmarkCatalog> load(InputStream input)throws IOException{
        if(input==null)throw new IOException("missing landmarks");
        List<LandmarkCatalog> a=new ArrayList<>();Set<String> ids=new HashSet<>();
        try(BufferedReader r=new BufferedReader(new InputStreamReader(input,StandardCharsets.UTF_8))){
            String line;while((line=r.readLine())!=null){String[] p=line.split("\t");if(p.length!=6)throw new IOException("invalid landmark");
                LandmarkCatalog n=new LandmarkCatalog(Integer.parseInt(p[0]),p[1],p[2],Integer.parseInt(p[3]),Integer.parseInt(p[4]),Integer.parseInt(p[5]));
                if(n.stage<1||n.stage>9||!ids.add(n.id)||n.x/1024!=n.stage-1)throw new IOException("invalid location/id");a.add(n);
            }
        }return List.copyOf(a);
    }
    double distance(Location l){return Math.hypot(l.getX()-x,l.getZ()-z);}
}

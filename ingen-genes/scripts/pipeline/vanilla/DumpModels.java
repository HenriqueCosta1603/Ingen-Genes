/* Writes the vanilla models at rest as JSON. Run with the Mojang-mapped game jar and its libraries on the class path. */
import net.minecraft.client.model.geom.*;import net.minecraft.client.model.geom.builders.*;
import java.util.*;import java.lang.reflect.*;import com.mojang.blaze3d.vertex.PoseStack;
public class DumpModels{
 static StringBuilder o=new StringBuilder();static boolean first;
 static void walk(String n,ModelPart p,PoseStack s)throws Exception{
  s.pushPose();p.translateAndRotate(s);
  Field fc=ModelPart.class.getDeclaredField("cubes");fc.setAccessible(true);Field fh=ModelPart.class.getDeclaredField("children");fh.setAccessible(true);
  int i=0;for(Object c:(List<?>)fc.get(p)){Field fp=c.getClass().getDeclaredField("polygons");fp.setAccessible(true);
   for(Object q:(Object[])fp.get(c)){if(q==null)continue;Field fv=q.getClass().getDeclaredField("vertices");fv.setAccessible(true);Field fn=q.getClass().getDeclaredField("normal");fn.setAccessible(true);
    org.joml.Vector3f no=(org.joml.Vector3f)fn.get(q);
    if(!first)o.append(",\n");first=false;o.append("{\"part\":\""+n+"\",\"cube\":"+i+",\"n\":["+no.x+","+no.y+","+no.z+"],\"v\":[");int k=0;
    for(Object v:(Object[])fv.get(q)){Field a=v.getClass().getDeclaredField("pos"),u=v.getClass().getDeclaredField("u"),w=v.getClass().getDeclaredField("v");a.setAccessible(true);u.setAccessible(true);w.setAccessible(true);
     org.joml.Vector3f l=(org.joml.Vector3f)a.get(v);org.joml.Vector3f g=s.last().pose().transformPosition(new org.joml.Vector3f(l).div(16f)).mul(16f);
     o.append((k++>0?",":"")+"["+g.x+","+g.y+","+g.z+","+u.getFloat(v)+","+w.getFloat(v)+","+l.x+","+l.y+","+l.z+"]");}
    o.append("]}");}i++;}
  for(var e:((Map<String,ModelPart>)fh.get(p)).entrySet())walk(n.isEmpty()?e.getKey():n+"/"+e.getKey(),e.getValue(),s);
  s.popPose();}
 public static void main(String[] a)throws Exception{net.minecraft.SharedConstants.tryDetectVersion();net.minecraft.server.Bootstrap.bootStrap();
  var m=LayerDefinitions.createRoots();o.append("{");boolean f=true;
  for(var e:m.entrySet()){String k=e.getKey().getModel().getPath()+"#"+e.getKey().getLayer();if(!k.matches("(cow|mooshroom|pig|sheep|chicken|horse|donkey|mule|wolf|cat|ocelot|rabbit|fox|goat|llama|trader_llama|camel|polar_bear|panda|bee|parrot|turtle|frog|tadpole|axolotl|bat|dolphin|squid|glow_squid|cod|salmon|puffer.*|tropical.*|sniffer|armadillo|strider)#.*"))continue;
   o.append((f?"":",\n")+"\""+k+"\":{\"faces\":[");f=false;first=true;walk("",e.getValue().bakeRoot(),new PoseStack());
   Field fm=LayerDefinition.class.getDeclaredField("material");fm.setAccessible(true);Object mt=fm.get(e.getValue());Field fx=mt.getClass().getDeclaredField("xTexSize"),fy=mt.getClass().getDeclaredField("yTexSize");fx.setAccessible(true);fy.setAccessible(true);
   o.append("],\"tex\":["+fx.getInt(mt)+","+fy.getInt(mt)+"]}");}
  o.append("}");java.nio.file.Files.writeString(java.nio.file.Path.of(a[0]),o.toString());System.exit(0);}}

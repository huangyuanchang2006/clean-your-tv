import android.graphics.Bitmap;
import android.graphics.Color;
import android.media.MediaMetadataRetriever;
import java.io.*;
import java.util.Locale;

/** One-time offline frame extraction, run via app_process. Only reads the approved USB files. */
public class Frames {
    static boolean usable(Bitmap b) {
        if (b == null) return false;
        int lo=255, hi=0;
        for(int y=1;y<9;y++) for(int x=1;x<15;x++) {
            int p=b.getPixel(x*b.getWidth()/15,y*b.getHeight()/9);
            int l=(Color.red(p)+Color.green(p)*2+Color.blue(p))/4;
            lo=Math.min(l,lo); hi=Math.max(l,hi);
        }
        return hi-lo>46 && hi>68;
    }
    public static void main(String[] args) throws Exception {
        android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND);
        File dir=new File(args[0]);
        if (!dir.getCanonicalPath().startsWith("/sdcard/Android/data/org.xbmc.kodi/files/.kodi/") &&
            !dir.getCanonicalPath().startsWith("/storage/emulated/0/Android/data/org.xbmc.kodi/files/.kodi/")) throw new IOException("target");
        dir.mkdirs();
        int ok=0,fail=0,skip=0,limit=Integer.parseInt(args[1]);
        try(BufferedReader reader=new BufferedReader(new InputStreamReader(System.in,"UTF-8"))){
            String line;
            while(ok+fail<limit && (line=reader.readLine())!=null) {
                String[] row=line.split("\t",4);
                if(row.length!=4 || !row[0].matches("[a-f0-9]{20}") || !row[3].matches("/storage/[a-fA-F0-9-]+/.+\\.[mM][pP]4") || row[3].contains("/../"))throw new IOException("manifest");
                File src=new File(row[3]), out=new File(dir,row[0]+".jpg");
                if(out.length()>0) {skip++;continue;}
                if(src.length()!=Long.parseLong(row[1]) || src.lastModified()/1000!=Long.parseLong(row[2]))throw new IOException("media changed");
                MediaMetadataRetriever m=new MediaMetadataRetriever();
                Bitmap b=null;
                try {
                    try(FileInputStream in=new FileInputStream(src)){m.setDataSource(in.getFD());}
                    long ms=Long.parseLong(m.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION));
                    int w=Integer.parseInt(m.extractMetadata(MediaMetadataRetriever.METADATA_KEY_VIDEO_WIDTH));
                    int h=Integer.parseInt(m.extractMetadata(MediaMetadataRetriever.METADATA_KEY_VIDEO_HEIGHT));
                    int tw=Math.min(512,w), th=Math.max(1,tw*h/w);
                    for(int percent:new int[]{33+Integer.parseInt(row[0].substring(0,2),16)%31,71,22,53}) {
                        if(b!=null)b.recycle();
                        b=m.getScaledFrameAtTime(ms*percent*10L,MediaMetadataRetriever.OPTION_CLOSEST_SYNC,tw,th);
                        if(usable(b))break;
                    }
                    if(b==null)throw new IOException();
                    File tmp=new File(dir,row[0]+".tmp");
                    try(FileOutputStream stream=new FileOutputStream(tmp)) {
                        if(!b.compress(Bitmap.CompressFormat.JPEG,86,stream))throw new IOException();
                    }
                    if(!tmp.renameTo(out))throw new IOException();
                    ok++;
                } catch(Exception e) {fail++; System.out.println("miss "+row[0]+" "+e.getClass().getSimpleName());}
                finally {m.release();if(b!=null)b.recycle();}
                if((ok+fail)%40==0) System.out.println("done "+ok+" miss "+fail);
            }
        }
        System.out.println("total "+ok+" failed "+fail+" skipped "+skip);
    }
}

package com.gathin.tvhome;

import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.res.Resources;
import android.graphics.*;
import android.graphics.drawable.AdaptiveIconDrawable;
import android.graphics.drawable.Drawable;
import android.net.Uri;
import android.util.TypedValue;
import android.view.*;
import android.view.animation.DecelerateInterpolator;
import android.widget.FrameLayout;
import android.widget.TextClock;

/** Two media destinations. The utilities below them never replace the selected library. */
final class FamilyHome extends FrameLayout {
    private static final int JELLY = 0, USB = 1, INPUTS = 2, SETTINGS = 3;
    private static final String[] LABELS = {"Jellyfin", "USB 电影库", "HDMI", "系统设置"};
    private static final String CLIENT = "org.jellyfin.androidtv";
    private static final int WHITE = Color.WHITE;
    private final Tile[] tiles = new Tile[LABELS.length];
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG | Paint.FILTER_BITMAP_FLAG);
    private final Typeface medium = Typeface.create("sans-serif-medium", Typeface.NORMAL);
    private final Drawable backdrop;
    private final TextClock clock;
    private final DecelerateInterpolator easing = new DecelerateInterpolator(1.6f);
    private static final int W = 404, H = 246, STEP = 488, CY = 565;

    FamilyHome(MainActivity host, Runnable inputs, Runnable settings) {
        super(host);
        setWillNotDraw(false);
        setClipChildren(false);
        setClipToPadding(false);
        backdrop = host.getDrawable(R.drawable.alpine_lake);
        clock = new TextClock(host);
        clock.setFormat12Hour("h:mm a");
        clock.setFormat24Hour("HH:mm");
        clock.setTypeface(medium);
        clock.setTextColor(0xfaffffff);
        clock.setShadowLayer(8, 0, 2, 0x66040b20);
        clock.setGravity(Gravity.CENTER_VERTICAL | Gravity.RIGHT);
        clock.setIncludeFontPadding(false);
        clock.setFocusable(false);
        addView(clock);
        for (int i = 0; i < tiles.length; i++) {
            final int index = i;
            Tile t = tiles[i] = new Tile(host, i);
            t.setId(View.generateViewId());
            t.setFocusable(true);
            t.setFocusableInTouchMode(true);
            t.setContentDescription(LABELS[i]);
            t.setOnClickListener(v -> {
                switch (index) {
                    case JELLY:
                        host.open(new Intent(Intent.ACTION_MAIN)
                            .addCategory(Intent.CATEGORY_LEANBACK_LAUNCHER)
                            .setClassName(CLIENT, CLIENT + ".ui.startup.StartupActivity"));
                        break;
                    case USB:
                        host.open(new Intent(Intent.ACTION_GET_CONTENT)
                            .setClassName("org.xbmc.kodi", "org.xbmc.kodi.Splash")
                            .setData(Uri.parse("special://profile/playlists/video/USB/")));
                        break;
                    case INPUTS: inputs.run(); break;
                    case SETTINGS: settings.run(); break;
                }
            });
            t.setOnFocusChangeListener((v, focus) -> {
                float scale = focus && index < INPUTS ? 1.085f : 1f;
                v.animate().scaleX(scale).scaleY(scale).setDuration(175).setInterpolator(easing).start();
                v.invalidate();
            });
            addView(t);
        }
        for (int i = 0; i < tiles.length; i++) {
            tiles[i].setNextFocusUpId(tiles[i % 2].getId());
            tiles[i].setNextFocusDownId(tiles[2 + i % 2].getId());
            tiles[i].setNextFocusLeftId(tiles[i & ~1].getId());
            tiles[i].setNextFocusRightId(tiles[i | 1].getId());
        }
        // Mi TV kills apps with overlays when leaving their Activity.
        // Start the original guard via its exported receiver, without opening that Activity.
        tiles[USB].setOnLongClickListener(v -> {
            Intent start = new Intent("com.ts.launcher.START_TIMER")
                .setClassName("ai.threemi.tvtimer", "ai.threemi.tvtimer.BootReceiver")
                .addFlags(Intent.FLAG_INCLUDE_STOPPED_PACKAGES);
            try {
                host.sendBroadcast(start);
                v.performClick();
            } catch (SecurityException denied) {
                android.widget.Toast.makeText(host, "无法启动 TV Timer", android.widget.Toast.LENGTH_LONG).show();
            }
            return true;
        });
        tiles[USB].setFocusedByDefault(true);
    }

    private boolean timerHeld;
    boolean timerKey(android.view.KeyEvent event) {
        int key = event.getKeyCode();
        if (key == android.view.KeyEvent.KEYCODE_DPAD_CENTER ||
                key == android.view.KeyEvent.KEYCODE_ENTER) {
            if (event.getAction() == android.view.KeyEvent.ACTION_UP && timerHeld) {
                timerHeld = false;
                return true;
            }
            if (event.getAction() == android.view.KeyEvent.ACTION_DOWN) {
                if (event.getRepeatCount() == 0) timerHeld = false;
                else if (tiles[USB].isFocused()) {
                    if (!timerHeld) {
                        timerHeld = true;
                        tiles[USB].cancelLongPress();
                        tiles[USB].setPressed(false);
                        tiles[USB].performLongClick();
                    }
                    return true;
                }
            }
            return false;
        }
        if (!tiles[USB].isFocused() || event.getKeyCode() != android.view.KeyEvent.KEYCODE_MENU)
            return false;
        if (event.getAction() == android.view.KeyEvent.ACTION_UP && !event.isCanceled())
            tiles[USB].performLongClick();
        return true;
    }

    View inputButton() { return tiles[INPUTS]; }
    void resetFocus() { tiles[USB].requestFocus(); }

    private float unit() { return Math.min(getWidth() / 1920f, getHeight() / 1080f); }
    private static int exact(float n) { return MeasureSpec.makeMeasureSpec(Math.round(n), MeasureSpec.EXACTLY); }
    @Override protected void onMeasure(int w, int h) {
        int width = MeasureSpec.getSize(w), height = MeasureSpec.getSize(h);
        setMeasuredDimension(width, height);
        float u = Math.min(width / 1920f, height / 1080f);
        clock.setTextSize(TypedValue.COMPLEX_UNIT_PX, 41 * u);
        clock.measure(exact(320*u), exact(70*u));
        for (Tile t : tiles) {
            boolean media = t.index < INPUTS;
            t.measure(exact((media ? W + 56 : 242)*u), exact((media ? H + 124 : 84)*u));
        }
    }
    private void place(View v, float x, float y) {
        int l = Math.round(getWidth()/2f + (x-960)*unit());
        int t = Math.round(getHeight()/2f + (y-540)*unit());
        v.layout(l, t, l+v.getMeasuredWidth(), t+v.getMeasuredHeight());
    }
    @Override protected void onLayout(boolean changed, int l, int t, int r, int b) {
        place(clock, 1504, 56);
        for (Tile v : tiles) {
            int side = v.index % 2 == 0 ? -1 : 1;
            if (v.index < INPUTS) {
                place(v, 960 + side*STEP/2f - W/2f - 28, CY-H/2f-28);
                v.setPivotY((H/2f + 28)*unit());
            } else place(v, 960 + side*124 - 121, 886);
        }
        float s = Math.max(getWidth()/(float)backdrop.getIntrinsicWidth(),
                           getHeight()/(float)backdrop.getIntrinsicHeight());
        int dx = Math.round((getWidth() - s*backdrop.getIntrinsicWidth())/2);
        int dy = Math.round((getHeight() - s*backdrop.getIntrinsicHeight())/2);
        backdrop.setBounds(dx, dy, getWidth()-dx, getHeight()-dy);
    }

    private void fill(int color) {
        paint.setShader(null);
        paint.setStyle(Paint.Style.FILL);
        paint.setColor(color);
    }
    private void tint(Shader gradient) { fill(WHITE); paint.setShader(gradient); }
    private void stroke(int color, float width) {
        fill(color);
        paint.setStyle(Paint.Style.STROKE);
        paint.setStrokeWidth(width);
        paint.setStrokeJoin(Paint.Join.ROUND);
        paint.setStrokeCap(Paint.Cap.ROUND);
    }
    private void label(Canvas c, String title, float x, float y, float size, int color) {
        fill(color);
        paint.setTypeface(medium);
        paint.setTextAlign(Paint.Align.CENTER);
        paint.setTextSize(size);
        c.drawText(title, x, y-(paint.ascent()+paint.descent())/2f, paint);
    }
    @Override protected void onDraw(Canvas c) {
        backdrop.draw(c);
        tint(new LinearGradient(0, 0, 0, getHeight(),
            new int[]{0x46050b20,0x00071122,0x10031429,0x66020a18,0x88030816},
            new float[]{0,.24f,.4f,.73f,1}, Shader.TileMode.CLAMP));
        c.drawRect(0, 0, getWidth(), getHeight(), paint);
        c.save();
        c.translate(getWidth()/2f,getHeight()/2f);
        c.scale(unit(),unit());
        c.translate(-960,-540);
        fill(0x26dbeaff);
        c.drawRoundRect(708,880,1212,976,48,48,paint);
        stroke(0x30ffffff,1.5f);
        c.drawRoundRect(708,880,1212,976,48,48,paint);
        if (!tiles[INPUTS].hasFocus() && !tiles[SETTINGS].hasFocus()) {
            stroke(0x54ffffff,2);
            c.drawLine(960,909,960,947,paint);
        }
        c.restore();
    }

    // Use the installed app's own high-density foreground, without baking its assets into Home.
    private Drawable jellyfin(Context context) {
        PackageManager pm = context.getPackageManager();
        try {
            Resources app = pm.getResourcesForApplication(CLIENT);
            int id = app.getIdentifier("app_icon_foreground","drawable",CLIENT);
            if (id != 0) return app.getDrawableForDensity(id,640,null);
            Drawable d = pm.getApplicationIcon(CLIENT);
            return d instanceof AdaptiveIconDrawable ? ((AdaptiveIconDrawable)d).getForeground() : d;
        } catch (PackageManager.NameNotFoundException | Resources.NotFoundException missing) {
            return null;
        }
    }

    private final class Tile extends View {
        final int index;
        final Drawable icon;
        final Shader surface;
        Tile(Context ctx,int i) {
            super(ctx);
            index = i;
            icon = i == JELLY ? jellyfin(ctx) : i == USB ? null :
                ctx.getDrawable(i == INPUTS ? R.drawable.ic_input : R.drawable.ic_settings).mutate();
            surface = new LinearGradient(12,0,W-20,H,
                i == JELLY ? new int[]{0xff29284b,0xff10162d,0xff08223b}
                           : new int[]{0xff72e6ff,0xff227ff6,0xff4144ca},
                null, Shader.TileMode.CLAMP);
        }
        @Override public CharSequence getAccessibilityClassName() { return "android.widget.Button"; }
        @Override protected void onFocusChanged(boolean gain, int direction, Rect prev) {
            super.onFocusChanged(gain,direction,prev);
            FamilyHome.this.invalidate();
        }
        @Override protected void onDraw(Canvas c) {
            boolean active = isFocused() || isPressed();
            c.save();
            c.scale(unit(),unit());
            if (index < INPUTS) {
                c.translate(28,28);
                for (int i=1;i<=10;i++) {
                    fill(0x07000718);
                    c.drawRoundRect(-i, 7-i, W+i, H+7+i, 35+i,35+i,paint);
                }
                tint(surface);
                c.drawRoundRect(0,0,W,H,35,35,paint);
                stroke(0x48ffffff,2);
                c.drawRoundRect(1,1,W-1,H-1,34,34,paint);
                if (active) {
                    stroke(0xfffbfdff,5);
                    c.drawRoundRect(-6,-6,W+6,H+6,41,41,paint);
                }
                if (index == JELLY && icon != null) {
                    int r = 202;
                    icon.setBounds(W/2-r,H/2-r+4,W/2+r,H/2+r+4);
                    icon.draw(c);
                } else if (index == USB) drawMovies(c);
                else label(c,"Jellyfin",W/2f,H/2f,56,WHITE);
                label(c,LABELS[index],W/2f,H+54,40,active ? WHITE : 0xe5f3f6ff);
            } else {
                int ink = active ? 0xff101c35 : 0xffecf2ff;
                if (active) { fill(WHITE); c.drawRoundRect(0,0,242,84,42,42,paint); }
                paint.setTypeface(medium);
                paint.setTextSize(32);
                int x = Math.round((242-51-paint.measureText(LABELS[index]))/2);
                icon.setTint(ink);
                icon.setBounds(x,23,x+38,61);
                icon.draw(c);
                label(c,LABELS[index],(242+51)/2f,42,32,ink);
            }
            c.restore();
        }
    }

    private void drawMovies(Canvas c) {
        c.save();
        c.translate(W/2f,H/2f);
        fill(0x88062570);
        c.drawRoundRect(-87,-43,87,78,22,22,paint);
        fill(0x78ffffff);
        c.drawRoundRect(-57,-77,57,-49,11,11,paint);
        fill(0xff438cf2);
        c.drawRoundRect(-76,-65,76,-34,15,15,paint);
        fill(0xbfffffff);
        c.drawRoundRect(-73,-61,73,-29,13,13,paint);
        fill(0xff3785ee);
        c.drawRoundRect(-90,-49,90,75,23,23,paint);
        tint(new LinearGradient(0,-44,0,72,WHITE,0xffd8efff,Shader.TileMode.CLAMP));
        c.drawRoundRect(-87,-45,87,72,21,21,paint);
        Path play = new Path();
        play.moveTo(-18,-12);
        play.quadTo(-18,-20,-10,-16);
        play.lineTo(33,9);
        play.quadTo(41,14,33,19);
        play.lineTo(-10,44);
        play.quadTo(-18,48,-18,40);
        play.close();
        tint(new LinearGradient(0,-16,0,43,0xff38a7fe,0xff3858dd,Shader.TileMode.CLAMP));
        c.drawPath(play,paint);
        c.restore();
    }
}

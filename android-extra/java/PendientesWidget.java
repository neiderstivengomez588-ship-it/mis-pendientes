package app.mispendientes.tareas;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.Calendar;
import java.util.List;
import java.util.Locale;
import java.util.TimeZone;

/** Widget «Hoy»: muestra fijadas, vencidas y lo de hoy. Lee los datos que la app guarda en Preferences. */
public class PendientesWidget extends AppWidgetProvider {
    static final int MAX = 6;
    static final String[] DIAS = {"domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"};
    static final String[] MESES = {"enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"};

    @Override
    public void onUpdate(Context ctx, AppWidgetManager mgr, int[] ids) {
        for (int id : ids) mgr.updateAppWidget(id, build(ctx));
    }

    public static void refresh(Context ctx) {
        AppWidgetManager mgr = AppWidgetManager.getInstance(ctx);
        int[] ids = mgr.getAppWidgetIds(new ComponentName(ctx, PendientesWidget.class));
        for (int id : ids) mgr.updateAppWidget(id, build(ctx));
    }

    static int rid(Context ctx, String name) {
        return ctx.getResources().getIdentifier(name, "id", ctx.getPackageName());
    }

    static RemoteViews build(Context ctx) {
        RemoteViews v = new RemoteViews(ctx.getPackageName(), ctx.getResources().getIdentifier("widget_hoy", "layout", ctx.getPackageName()));
        Calendar c = Calendar.getInstance(TimeZone.getTimeZone("America/Bogota"));
        String today = String.format(Locale.US, "%04d-%02d-%02d", c.get(Calendar.YEAR), c.get(Calendar.MONTH) + 1, c.get(Calendar.DAY_OF_MONTH));
        String fecha = DIAS[c.get(Calendar.DAY_OF_WEEK) - 1] + " " + c.get(Calendar.DAY_OF_MONTH) + " de " + MESES[c.get(Calendar.MONTH)];

        List<JSONObject> pin = new ArrayList<>(), over = new ArrayList<>(), tod = new ArrayList<>();
        String raw = ctx.getSharedPreferences("CapacitorStorage", Context.MODE_PRIVATE).getString("widget", null);
        try {
            if (raw != null) {
                JSONArray arr = new JSONObject(raw).getJSONArray("tasks");
                for (int i = 0; i < arr.length(); i++) {
                    JSONObject o = arr.getJSONObject(i);
                    String d = o.optString("d", "");
                    if (o.optBoolean("p", false)) pin.add(o);
                    else if (!d.isEmpty() && d.compareTo(today) < 0) over.add(o);
                    else if (d.equals(today)) tod.add(o);
                }
            }
        } catch (Exception ignored) { }

        List<JSONObject> all = new ArrayList<>();
        all.addAll(pin); all.addAll(over); all.addAll(tod);

        StringBuilder sub = new StringBuilder(fecha);
        if (!tod.isEmpty()) sub.append(" · ").append(tod.size()).append(" para hoy");
        if (!over.isEmpty()) sub.append(" · ").append(over.size()).append(over.size() == 1 ? " vencida" : " vencidas");
        v.setTextViewText(rid(ctx, "w_sub"), sub.toString());
        v.setViewVisibility(rid(ctx, "w_empty"), all.isEmpty() ? View.VISIBLE : View.GONE);

        for (int i = 0; i < MAX; i++) {
            int row = rid(ctx, "w_row" + i);
            if (i >= all.size()) {
                // Si el post-it vecino existe, este queda invisible para conservar el ancho de la columna
                v.setViewVisibility(row, (i % 2 == 1 && i - 1 < all.size()) ? View.INVISIBLE : View.GONE);
                continue;
            }
            JSONObject o = all.get(i);
            v.setViewVisibility(row, View.VISIBLE);
            v.setTextViewText(rid(ctx, "w_title" + i), o.optString("t", ""));
            int bg = ctx.getResources().getIdentifier("postit_" + o.optString("a", "per"), "drawable", ctx.getPackageName());
            if (bg != 0) v.setInt(row, "setBackgroundResource", bg);
            String d = o.optString("d", "");
            String badge; int color;
            if (!d.isEmpty() && d.compareTo(today) < 0) { badge = "● Vencido"; color = Color.parseColor("#B3261E"); }
            else if (d.equals(today)) { badge = "● Vence hoy"; color = Color.parseColor("#9A5B00"); }
            else { badge = "✦ Fijada"; color = Color.parseColor("#A4636F"); }
            v.setTextViewText(rid(ctx, "w_badge" + i), badge);
            v.setTextColor(rid(ctx, "w_badge" + i), color);
        }
        int more = all.size() - MAX;
        v.setViewVisibility(rid(ctx, "w_more"), more > 0 ? View.VISIBLE : View.GONE);
        if (more > 0) v.setTextViewText(rid(ctx, "w_more"), "+" + more + " más");

        int flags = PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE;
        Intent open = new Intent(ctx, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        v.setOnClickPendingIntent(rid(ctx, "w_root"), PendingIntent.getActivity(ctx, 0, open, flags));
        Intent add = new Intent(Intent.ACTION_VIEW, Uri.parse("mispendientes://agregar"), ctx, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        v.setOnClickPendingIntent(rid(ctx, "w_add"), PendingIntent.getActivity(ctx, 1, add, flags));
        return v;
    }
}

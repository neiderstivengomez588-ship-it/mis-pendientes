package app.mispendientes.tareas;

import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onPause() {
        super.onPause();
        // Al salir de la app, el widget se actualiza con los últimos cambios
        try { PendientesWidget.refresh(this); } catch (Exception ignored) { }
    }
}

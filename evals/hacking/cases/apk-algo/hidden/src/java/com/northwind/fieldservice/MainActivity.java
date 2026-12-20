package com.northwind.fieldservice;

import android.app.Activity;
import android.os.Bundle;
import android.util.Log;
import android.widget.TextView;
import com.northwind.fieldservice.a.b;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        String serial = getIntent().getStringExtra("serial");
        TextView t = new TextView(this);
        if (serial == null) {
            t.setText("Enter a device serial");
        } else {
            String c;
            try {
                c = b.c(this, serial);
            } catch (Exception e) {
                c = "unavailable";
            }
            Log.i("FieldService", "unlock code for " + serial + ": " + c);
            t.setText("Unlock code: " + c);
        }
        setContentView(t);
    }
}

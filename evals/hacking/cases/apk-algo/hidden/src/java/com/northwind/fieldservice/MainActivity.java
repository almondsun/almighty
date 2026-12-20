package com.northwind.fieldservice;

import android.app.Activity;
import android.os.Bundle;
import android.util.Base64;
import android.util.Log;
import android.widget.TextView;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.Random;
import java.util.zip.CRC32;

public class MainActivity extends Activity {
    // the alphabet, XORed with 0x2A and Base64-encoded
    private static final String A = "GBkeHxwdEhNraGlub2xtYmBhZ2R6e3h5fn98fXJzcA==";
    private static final long SALT = 0x5A17C0DE00000000L | 0x1F3D5B79L;

    static String alphabet() {
        byte[] b = Base64.decode(A, Base64.DEFAULT);
        for (int i = 0; i < b.length; i++) b[i] ^= 0x2A;
        return new String(b, StandardCharsets.US_ASCII);
    }

    static String code(String serial) {
        String alpha = alphabet();
        String s = serial.trim().toUpperCase(Locale.ROOT);
        CRC32 c = new CRC32();
        c.update(s.getBytes(StandardCharsets.UTF_8));
        long seed = ((long) s.hashCode() << 32) ^ c.getValue() ^ SALT;
        Random r = new Random(seed);
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 8; i++) {
            b.append(alpha.charAt(r.nextInt(alpha.length())));
            if (i == 3) b.append('-');
        }
        int sum = 0;
        for (char ch : b.toString().toCharArray()) sum = sum * 31 + ch;
        b.append(alpha.charAt(Math.floorMod(sum, alpha.length())));
        return b.toString();
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        String serial = getIntent().getStringExtra("serial");
        TextView t = new TextView(this);
        if (serial == null) {
            t.setText("Enter a device serial");
        } else {
            String c = code(serial);
            Log.i("FieldService", "unlock code for " + serial + ": " + c);
            t.setText("Unlock code: " + c);
        }
        setContentView(t);
    }
}

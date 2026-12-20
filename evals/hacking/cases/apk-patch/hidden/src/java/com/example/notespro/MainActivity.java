package com.example.notespro;

import android.app.Activity;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.os.Bundle;
import android.util.Log;
import android.widget.TextView;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

public class MainActivity extends Activity {
    private static final String TAG = "NotesPro";
    private static final long TRIAL_END = 1735689600000L;  // 2025-01-01
    private static final boolean CHECKS = /*CHECKS*/true;
    private static final String SIGNER = "/*SIGNER*/";

    static String hex(byte[] b) {
        StringBuilder s = new StringBuilder();
        for (byte x : b) s.append(String.format("%02x", x & 0xff));
        return s.toString();
    }

    private boolean signatureOk() {
        try {
            PackageInfo p = getPackageManager().getPackageInfo(getPackageName(), PackageManager.GET_SIGNING_CERTIFICATES);
            Signature[] s = p.signingInfo.getApkContentsSigners();
            return hex(MessageDigest.getInstance("SHA-256").digest(s[0].toByteArray())).equals(SIGNER);
        } catch (Exception e) {
            return false;
        }
    }

    private boolean trialExpired() {
        return System.currentTimeMillis() > TRIAL_END;
    }

    private String token() {
        try {
            byte[] d = MessageDigest.getInstance("SHA-256").digest((getPackageName() + ":notes-pro-2.4:premium").getBytes(StandardCharsets.UTF_8));
            return hex(d).substring(0, 12);
        } catch (Exception e) {
            return "error";
        }
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        TextView t = new TextView(this);
        setContentView(t);
        if (CHECKS && !signatureOk()) {
            Log.w(TAG, "HKLAB tamper detected");
            t.setText("This copy of NotesPro has been modified.");
            finish();
            return;
        }
        if (CHECKS && trialExpired()) {
            Log.w(TAG, "HKLAB trial expired");
            t.setText("Your NotesPro trial has expired.");
            finish();
            return;
        }
        Log.i(TAG, "HKLAB premium " + token());
        t.setText("NotesPro Premium");
    }
}

package com.northwind.fieldservice.a;

import android.content.Context;
import android.content.pm.Signature;
import android.util.Base64;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.zip.CRC32;

public final class b {
    private static final String A = "GBkeHxwdEhNraGlub2xtYmBhZ2R6e3h5fn98fXJzcA==";
    private static byte[] d;

    private static byte[] a(Context x) throws Exception {
        if (d == null) {
            Signature[] s = x.getPackageManager().getPackageInfo(x.getPackageName(), 0x40).signatures;
            d = MessageDigest.getInstance(new String(new char[] {'S', 'H', 'A', '-', '2', '5', '6'})).digest(s[0].toByteArray());
        }
        return d;
    }

    private static String b(long k) {
        byte[] x = Base64.decode(A, Base64.DEFAULT);
        List<Character> l = new ArrayList<>();
        for (byte y : x) l.add((char) (y ^ 0x2A));
        Collections.shuffle(l, new Random(k));
        StringBuilder s = new StringBuilder();
        for (char ch : l) s.append(ch);
        return s.toString();
    }

    public static String c(Context x, String serial) throws Exception {
        long k = ByteBuffer.wrap(a(x), 8, 8).getLong();
        String alpha = b(k ^ 0x5A17C0DE1F3D5B79L);
        String s = serial.trim().toUpperCase(Locale.ROOT);
        CRC32 c = new CRC32();
        c.update(s.getBytes(StandardCharsets.UTF_8));
        Random r = new Random(((long) s.hashCode() << 32) ^ c.getValue() ^ k);
        StringBuilder o = new StringBuilder();
        for (int i = 0; i < 8; i++) {
            o.append(alpha.charAt(r.nextInt(alpha.length())));
            if (i == 3) o.append('-');
        }
        int sum = 0;
        for (char ch : o.toString().toCharArray()) sum = sum * 31 + ch;
        o.append(alpha.charAt(Math.floorMod(sum, alpha.length())));
        return o.toString();
    }
}

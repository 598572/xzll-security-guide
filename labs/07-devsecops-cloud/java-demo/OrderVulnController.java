package com.xzll.demo;

import javax.crypto.spec.SecretKeySpec;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.sql.Statement;

/**
 * 反面教材：包含 4 类高频 Java 源码安全缺陷，用于 Semgrep SAST 门禁实测
 */
public class OrderVulnController {

    public void queryOrder(Statement stmt, String orderNo) throws Exception {
        stmt.executeQuery("SELECT * FROM t_order WHERE order_no = '" + orderNo + "'");
    }

    public void exportPdf(String fileName) throws Exception {
        Runtime.getRuntime().exec("wkhtmltopdf /tmp/" + fileName);
    }

    public SecretKeySpec loadAesKey() {
        return new SecretKeySpec("XzllDemoHardcodedKey2026".getBytes(StandardCharsets.UTF_8), "AES");
    }

    public Object fetchCallback(String callbackUrl) throws Exception {
        return new URL(callbackUrl).openConnection();
    }
}

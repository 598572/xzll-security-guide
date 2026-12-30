package com.xzll.demo;

import javax.crypto.spec.SecretKeySpec;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.util.Base64;
import java.util.Set;

/**
 * 正面修复：参数化查询、白名单校验、环境变量/KMS 注入密钥、安全 HttpClient
 */
public class OrderSafeController {
    private static final Set<String> ALLOWED_HOSTS = Set.of("api.partner.example.com");

    public void queryOrder(Connection conn, String orderNo) throws Exception {
        try (PreparedStatement ps = conn.prepareStatement("SELECT * FROM t_order WHERE order_no = ?")) {
            ps.setString(1, orderNo);
            ps.executeQuery();
        }
    }

    public void exportPdf(String fileId) throws Exception {
        if (!fileId.matches("^[a-zA-Z0-9_-]{8,32}$")) {
            throw new IllegalArgumentException("Invalid fileId");
        }
        new ProcessBuilder("/usr/bin/wkhtmltopdf", "/tmp/" + fileId + ".html", "/tmp/" + fileId + ".pdf").start();
    }

    public SecretKeySpec loadAesKeyFromKmsEnv() {
        byte[] raw = Base64.getDecoder().decode(System.getenv("ORDER_DEK_B64"));
        return new SecretKeySpec(raw, "AES");
    }

    public HttpRequest buildSafeCallback(String callbackUrl) {
        URI uri = URI.create(callbackUrl);
        if (!"https".equalsIgnoreCase(uri.getScheme()) || !ALLOWED_HOSTS.contains(uri.getHost())) {
            throw new SecurityException("Blocked untrusted host");
        }
        return HttpRequest.newBuilder(uri).GET().build();
    }
}

#!/usr/bin/env bash
# Deploy isolated benign Blue-Team Incident Response drill container on ESXi vm-200.
# Contains ZERO malicious payloads — only inert marker files and harmless sleep/Java demo processes
# so blue-team detection commands (ps, ls /proc/*/exe, stat, sha256sum, jps, jcmd, ir_triage.sh)
# execute authentically without touching the host OS.
set -euo pipefail

docker rm -f xzll-ir-lab05 2>/dev/null || true

docker run -d --name xzll-ir-lab05 \
  --hostname ir-drill-node05 \
  --network none \
  -v ~/xzll-lab-05/ir_triage.sh:/usr/local/bin/ir_triage.sh:ro \
  eclipse-temurin:21-jdk \
  bash -c '
    mkdir -p /var/www/app/upload /var/www/app/static /tmp/.cache /root/.ssh /etc/cron.d /opt/demo-java

    # 1. Clean web baseline + SHA-256 manifest
    echo "<html><body>OK</body></html>" > /var/www/app/index.jsp
    echo "<% /* health check */ %>" > /var/www/app/health.jsp
    (cd /var/www/app && sha256sum index.jsp health.jsp > /etc/web_baseline.sha256)

    # 2. Plant completely benign WebShell-training marker files (one with backdated mtime!)
    cat > /var/www/app/upload/avatar_cache.jsp << "EOF"
<%-- IR_DRILL_MARKER: Benign training stub simulating Runtime.getRuntime keyword for blue-team grep --%>
EOF
    cat > /var/www/app/static/logo.jsp << "EOF"
<%-- IR_DRILL_MARKER: Benign stub with spoofed mtime to prove stat ctime catches touch -d --%>
EOF
    touch -d "2024-01-15 08:30:00" /var/www/app/static/logo.jsp

    # 3. Harmless dummy process running from /tmp/.cache AND another whose binary was deleted after start
    cp /bin/bash /tmp/.cache/demo-miner-sim
    /tmp/.cache/demo-miner-sim -c "sleep 86400; true" &
    cp /bin/bash /tmp/.cache/ghost-worker
    /tmp/.cache/ghost-worker -c "sleep 86400; true" &
    sleep 0.4
    rm -f /tmp/.cache/ghost-worker

    # 4. Harmless Demo Java Web Server (pure JDK HttpServer on 127.0.0.1:8080 + benign extra port 127.0.0.1:4444)
    cat > /opt/demo-java/DemoApp.java << "EOF"
import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.net.ServerSocket;

public class DemoApp {
    public static void main(String[] args) throws Exception {
        HttpServer srv = HttpServer.create(new InetSocketAddress("127.0.0.1", 8080), 0);
        srv.createContext("/health", ex -> {
            byte[] b = "{\"status\":\"ok\"}".getBytes();
            ex.sendResponseHeaders(200, b.length);
            ex.getResponseBody().write(b);
            ex.close();
        });
        srv.start();
        // Harmless extra local socket on 4444 for blue-team port triage demo
        ServerSocket demoSock = new ServerSocket(4444, 5, java.net.InetAddress.getByName("127.0.0.1"));
        Thread.sleep(86400_000L);
        demoSock.close();
    }
}
EOF
    javac /opt/demo-java/DemoApp.java
    java -Djava.net.preferIPv4Stack=true -cp /opt/demo-java -Dapp.name=order-service DemoApp &

    # 5. Benign persistence training markers (cron entry comment, dummy SSH key, harmless SUID copy of /bin/true)
    echo "# IR_DRILL benign cron marker: */5 * * * * root /bin/true # simulated curl persistence" > /etc/cron.d/demo_sync
    echo "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIDEMO_IR_DRILL_UNAUTHORIZED_KEY rogue@drill" > /root/.ssh/authorized_keys
    cp /bin/true /tmp/.cache/suid_marker_true
    chmod 4755 /tmp/.cache/suid_marker_true

    sleep infinity
  '

sleep 2
docker ps --filter name=xzll-ir-lab05
docker exec xzll-ir-lab05 bash /usr/local/bin/ir_triage.sh

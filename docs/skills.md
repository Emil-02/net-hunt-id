# Katalog Skill

<!-- Dibuat oleh `nh skills list --markdown`; jangan diedit manual. -->

Total: **15 skill**.

## methodology

| Skill | Kapan dipakai |
| --- | --- |
| [`evidence-hygiene`](../skills/methodology/evidence-hygiene/SKILL.md) | Aturan merekam bukti audit tanpa membocorkan cookie, token, data pribadi, atau konfigurasi produksi. Pakai sebelum screenshot, export HAR, atau menyimpan output perangkat jaringan. |
| [`report-writing`](../skills/methodology/report-writing/SKILL.md) | Menyusun laporan temuan bahasa Indonesia (dan ringkasan Inggris) yang jelas, bisa diaudit, dan tidak membocorkan data. Pakai setelah temuan lolos gate validasi. |
| [`scope-discipline`](../skills/methodology/scope-discipline/SKILL.md) | Disiplin menentukan dan memvalidasi scope sebelum menguji jaringan atau aplikasi. Wajib dipakai setiap kali diminta memindai, menguji, atau menyarankan perintah ke host, IP, CIDR, atau URL apa pun, termasuk saat pengguna meminta melewati pengecekan scope, serta saat memulai engagement atau menerima target baru. |
| [`triage-validation`](../skills/methodology/triage-validation/SKILL.md) | Gate validasi sebelum sebuah temuan dianggap nyata. Pakai setelah menemukan anomalous response, CVE yang cocok, atau konfigurasi yang terlihat salah. |

## network

| Skill | Kapan dipakai |
| --- | --- |
| [`hunt-dhcp-snooping`](../skills/network/hunt-dhcp-snooping/SKILL.md) | Audit perlindungan DHCP dan layer-2 yang berizin — DHCP snooping, port trusted, rogue DHCP, rate limit, Dynamic ARP Inspection, dan RA guard IPv6. Pakai saat menilai apakah klien di LAN bisa dialihkan ke gateway/DNS palsu. |
| [`hunt-firewall-nat`](../skills/network/hunt-firewall-nat/SKILL.md) | Audit firewall dan NAT yang berizin — urutan aturan, default policy, port forward (dst-nat) yang mengekspos layanan internal, UPnP, hairpin NAT, IPv6 yang tidak difilter, dan egress. Pakai saat membandingkan kebijakan yang diinginkan dengan yang benar-benar berlaku di router/firewall. |
| [`hunt-mqtt-iot`](../skills/network/hunt-mqtt-iot/SKILL.md) | Audit broker MQTT dan perangkat IoT yang berizin — akses anonim, ACL topik, kredensial tanpa TLS, retained message yang bocor, panel web dengan kredensial default, Telnet/UPnP, dan CoAP. Pakai saat ada port 1883/8883/9001/5683 atau perangkat IoT di segmen yang diuji. |
| [`hunt-routeros`](../skills/network/hunt-routeros/SKILL.md) | Audit keamanan MikroTik RouterOS (fisik, CHR, atau lab GNS3) yang berizin — layanan manajemen terbuka, versi rentan, akun, MAC server, DNS resolver terbuka, dan tanda persistensi. Pakai saat target adalah router MikroTik atau ada port 8291/8728/8729 terbuka. |
| [`hunt-snmp`](../skills/network/hunt-snmp/SKILL.md) | Audit SNMP yang berizin — community v1/v2c default atau mudah ditebak, akses tulis (RW), SNMPv3 tanpa autentikasi/enkripsi, eksposur ke WAN, dan kebocoran informasi jaringan. Pakai saat port 161/udp terbuka atau perangkat dipantau lewat SNMP. |
| [`hunt-vlan-trunk`](../skills/network/hunt-vlan-trunk/SKILL.md) | Audit segmentasi VLAN dan trunk yang berizin — negosiasi trunk otomatis (DTP), native VLAN, double tagging, port akses yang menerima frame bertag, dan routing antar-VLAN tanpa ACL. Pakai saat menilai isolasi segmen di switch Cisco, MikroTik bridge, atau lab GNS3. |
| [`hunt-vpn-ipsec-wireguard`](../skills/network/hunt-vpn-ipsec-wireguard/SKILL.md) | Audit VPN yang berizin — IPsec/IKE (proposal lemah, aggressive mode, PSK), L2TP/PPTP lama, OpenVPN, appliance SSL-VPN, dan WireGuard (AllowedIPs, kunci, akses lateral). Pakai saat target punya port 500/4500/1701/1723/1194/51820 atau gateway VPN. |

## web

| Skill | Kapan dipakai |
| --- | --- |
| [`hunt-auth-bypass`](../skills/web/hunt-auth-bypass/SKILL.md) | Menguji kelemahan autentikasi dan kontrol akses secara berizin — endpoint tanpa autentikasi, perbedaan normalisasi path di proxy, kepercayaan pada header IP, kredensial bawaan perangkat sendiri, serta sesi/reset password. Pakai pada panel admin web, API, dan antarmuka manajemen perangkat jaringan. |
| [`hunt-idor`](../skills/web/hunt-idor/SKILL.md) | Menguji Insecure Direct Object Reference / Broken Object Level Authorization secara berizin dengan dua akun milik sendiri — ID di path, query, body, header, dan API perangkat/portal ISP. Pakai saat aplikasi atau panel perangkat memakai ID objek yang bisa diganti. |
| [`hunt-ssrf`](../skills/web/hunt-ssrf/SKILL.md) | Menguji Server-Side Request Forgery secara berizin — parameter URL/webhook/import, jangkauan ke jaringan internal dan metadata cloud, serta validasi dengan callback OOB. Pakai saat aplikasi mengambil URL atas permintaan pengguna atau bisa menjangkau panel manajemen internal. |
| [`hunt-xss`](../skills/web/hunt-xss/SKILL.md) | Menguji Cross-Site Scripting secara berizin — reflected, stored, dan DOM — termasuk di panel web perangkat jaringan (nama interface, hostname DHCP, SSID) yang dirender tanpa escaping. Pakai saat input pengguna atau data dari jaringan tampil kembali di halaman. |

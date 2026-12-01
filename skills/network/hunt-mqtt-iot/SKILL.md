---
name: hunt-mqtt-iot
description: Audit broker MQTT dan perangkat IoT yang berizin — akses anonim, ACL topik, kredensial tanpa TLS, retained message yang bocor, panel web dengan kredensial default, Telnet/UPnP, dan CoAP. Pakai saat ada port 1883/8883/9001/5683 atau perangkat IoT di segmen yang diuji.
license: MIT
metadata:
  author: Emil Rahmat
  category: network
  version: "0.1"
---

# Audit MQTT & IoT

## Konteks

Broker MQTT menjadi pusat sensor dan aktuator. Broker yang menerima klien anonim atau tanpa ACL memungkinkan siapa pun membaca semua telemetri dan mengirim perintah ke perangkat. Perangkat IoT sendiri sering membawa Telnet, panel web dengan kredensial default, dan UPnP yang membuka port ke internet.

## Pemeriksaan

1. **Identifikasi:** `nmap -Pn -sV -p 1883,8883,8080,8083,9001 <ip>` dan `sudo nmap -Pn -sU -p 1900,5683 <ip>`.
2. **Akses anonim (baca terbatas):**
   - `mosquitto_sub -h <ip> -t '$SYS/#' -v -C 5 -W 10` → versi broker dan statistik.
   - `mosquitto_sub -h <ip> -t '#' -v -C 20 -W 10 | cut -d' ' -f1` → hanya ambil sedikit pesan dan simpan *nama topik* saja, bukan isi payload yang mungkin berisi data pribadi/lokasi. Pesan *retained* langsung terkirim begitu subscribe, jadi topik lama ikut terlihat.
   - Atau `nmap -Pn -n -p 1883 --script mqtt-subscribe <ip>`. Script ini **menampilkan payload terakhir** setiap topik, termasuk topik perintah/aktuator, jadi redaksi outputnya sebelum disimpan.
3. **ACL tulis.** Jangan publish ke topik perintah/aktuator. Uji hanya ke topik milikmu, mis. `nh-test/<acak>`, lalu cek apakah topik yang seharusnya terlarang (mis. prefix perangkat lain) bisa di-subscribe/publish oleh akun berhak rendah — gunakan dua akun uji di lab.
   Penolakan ACL Mosquitto **diam**: subscribe hanya *timeout* dan publish QoS 0 tidak menampilkan error. Buktikan dari sisi penerima, yaitu akun B tidak menerima pesan dari akun A, bukan dari ada atau tidaknya pesan error.
4. **TLS:** `openssl s_client -connect <ip>:8883 -servername <host>`; periksa apakah klien memverifikasi sertifikat dan apakah port 1883 tanpa TLS masih menerima login dengan kata sandi.
5. **Review konfigurasi broker** (Mosquitto): `allow_anonymous`, `password_file`, `acl_file`, `listener`, `require_certificate`.
6. **Perangkat IoT:** Telnet/SSH terbuka, panel web (cek dokumentasi vendor untuk kredensial bawaan pada perangkat *milik sendiri*), firmware lama, UPnP (`upnpc -l`).
7. **Lab:** gunakan testbed seperti `iot-flow-ids-lab` untuk mereproduksi dan sekaligus menghasilkan data deteksi.

## Bukti minimal

- Output subscribe terbatas yang membuktikan akses (payload diredaksi atau dihilangkan).
- Bukti ACL: akun A bisa mengakses topik akun B di lab.
- Konfigurasi broker terkait.

## Gate validasi

- [ ] Tidak ada publish ke topik yang menggerakkan perangkat nyata.
- [ ] Data pribadi/lokasi dalam payload tidak disimpan di laporan.
- [ ] Broker yang "anonim" bukan broker publik uji coba yang memang sengaja terbuka.

## Kesalahan umum

- Subscribe `#` tanpa batas lalu menyimpan ribuan pesan milik pengguna.
- Menganggap port 1883 terbuka = anonim diizinkan (Mosquitto 2.x menolak anonim secara default bila listener dikonfigurasi).
- Mengirim payload uji ke topik aktuator "sekadar mencoba".

## Perbaikan

- `allow_anonymous false`, akun per perangkat, ACL per prefix topik. Diuji dengan Mosquitto 2.1.2: anonim dan password salah ditolak, dan setiap akun hanya bisa membaca/menulis prefix miliknya.
  ```text
  # mosquitto.conf
  listener 1883
  allow_anonymous false
  password_file /etc/mosquitto/passwd
  acl_file /etc/mosquitto/acl

  # acl
  user sensor1
  topic readwrite rumah/sensor1/#
  ```
  Buat password dengan `mosquitto_passwd -c /etc/mosquitto/passwd sensor1` (izin berkas 600).
- TLS di 8883 dengan verifikasi sertifikat; tutup 1883 dari jaringan tidak tepercaya.
- Segmentasi VLAN IoT, matikan Telnet/UPnP, ganti kredensial bawaan, update firmware.

## English summary

Check MQTT brokers for anonymous access, missing topic ACLs, plaintext credentials, and retained-message leaks using strictly limited subscriptions. Never publish to actuator topics. Review IoT devices for Telnet, default panels, UPnP, and stale firmware.

## Sumber

- Dokumentasi Eclipse Mosquitto (`mosquitto.conf`, ACL).
- Spesifikasi MQTT 3.1.1 / 5.0 (OASIS).

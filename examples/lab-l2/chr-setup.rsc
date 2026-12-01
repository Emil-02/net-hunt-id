# Konfigurasi awal CHR untuk lab L2 (sengaja belum di-hardening).
/interface bridge add name=bridge1 vlan-filtering=no
/interface bridge port add bridge=bridge1 interface=ether2 pvid=10
/interface bridge port add bridge=bridge1 interface=ether3 pvid=20
/interface bridge port add bridge=bridge1 interface=ether4 pvid=10
/interface bridge vlan add bridge=bridge1 vlan-ids=10 tagged=bridge1 untagged=ether2,ether4
/interface bridge vlan add bridge=bridge1 vlan-ids=20 tagged=bridge1 untagged=ether3
/interface vlan add name=vlan10 interface=bridge1 vlan-id=10
/interface vlan add name=vlan20 interface=bridge1 vlan-id=20
/ip address add address=10.10.0.1/24 interface=vlan10
/ip address add address=10.20.0.1/24 interface=vlan20
/ip pool add name=p10 ranges=10.10.0.100-10.10.0.150
/ip pool add name=p20 ranges=10.20.0.100-10.20.0.150
/ip dhcp-server add name=d10 interface=vlan10 address-pool=p10
/ip dhcp-server add name=d20 interface=vlan20 address-pool=p20
/ip dhcp-server network add address=10.10.0.0/24 gateway=10.10.0.1 dns-server=10.10.0.1
/ip dhcp-server network add address=10.20.0.0/24 gateway=10.20.0.1 dns-server=10.20.0.1
/interface bridge set bridge1 vlan-filtering=yes

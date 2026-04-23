import subprocess
import re

SWITCHES = ['s1', 's2', 's3']

def get_flows(switch):
    result = subprocess.run(
        ['sudo', 'ovs-ofctl', 'dump-flows', switch],
        capture_output=True, text=True
    )
    return result.stdout

def parse_flows(raw, switch_name):
    flows = []
    for line in raw.strip().split('\n'):
        if 'cookie=' not in line:
            continue
        pkts = re.search(r'n_packets=(\d+)', line)
        byts = re.search(r'n_bytes=(\d+)', line)
        duration = re.search(r'duration=([\d.]+)s', line)
        actions = re.search(r'actions=(.+)', line)
        dl_src = re.search(r'dl_src=([\w:]+)', line)
        dl_dst = re.search(r'dl_dst=([\w:]+)', line)

        pkt_count = int(pkts.group(1)) if pkts else 0
        flows.append({
            'switch': switch_name,
            'packets': pkt_count,
            'bytes': int(byts.group(1)) if byts else 0,
            'duration': float(duration.group(1)) if duration else 0,
            'actions': actions.group(1) if actions else 'N/A',
            'src_mac': dl_src.group(1) if dl_src else 'N/A',
            'dst_mac': dl_dst.group(1) if dl_dst else 'N/A',
            'status': 'ACTIVE' if pkt_count > 0 else 'UNUSED'
        })
    return flows

def analyze_all():
    print("\n" + "="*60)
    print("       MULTI-SWITCH FLOW TABLE ANALYZER")
    print("="*60)
    for sw in SWITCHES:
        raw = get_flows(sw)
        flows = parse_flows(raw, sw)
        active = [f for f in flows if f['status'] == 'ACTIVE']
        unused = [f for f in flows if f['status'] == 'UNUSED']
        print(f"\n Switch: {sw.upper()} | Total: {len(flows)} | Active: {len(active)} | Unused: {len(unused)}")
        print("-"*60)
        for f in flows:
            status_icon = "✅" if f['status'] == 'ACTIVE' else "❌"
            print(f"  {status_icon} [{f['status']}] pkts={f['packets']} bytes={f['bytes']} | {f['actions']}")
    print("\n" + "="*60)

if __name__ == '__main__':
    analyze_all()

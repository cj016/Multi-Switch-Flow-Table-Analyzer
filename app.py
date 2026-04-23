from flask import Flask, jsonify
import subprocess, re

app = Flask(__name__)
SWITCHES = ['s1', 's2', 's3']

def get_parsed_flows(switch):
    result = subprocess.run(
        ['sudo', 'ovs-ofctl', 'dump-flows', switch],
        capture_output=True, text=True
    )
    flows = []
    for line in result.stdout.strip().split('\n'):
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
            'switch': switch,
            'packets': pkt_count,
            'bytes': int(byts.group(1)) if byts else 0,
            'duration': float(duration.group(1)) if duration else 0,
            'actions': actions.group(1) if actions else 'N/A',
            'src_mac': dl_src.group(1) if dl_src else 'N/A',
            'dst_mac': dl_dst.group(1) if dl_dst else 'N/A',
            'status': 'ACTIVE' if pkt_count > 0 else 'UNUSED'
        })
    return flows

@app.route('/api/flows')
def api_flows():
    data = {}
    for sw in SWITCHES:
        flows = get_parsed_flows(sw)
        data[sw] = {
            'flows': flows,
            'total': len(flows),
            'active': len([f for f in flows if f['status'] == 'ACTIVE']),
            'unused': len([f for f in flows if f['status'] == 'UNUSED'])
        }
    return jsonify(data)

@app.route('/')
def dashboard():
    with open('dashboard.html') as f:
        return f.read()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

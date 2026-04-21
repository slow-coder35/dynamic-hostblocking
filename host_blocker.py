from pox.core import core
import pox.openflow.libopenflow_01 as of
from pox.lib.util import dpid_to_str
from pox.lib.addresses import EthAddr  # Add this line
import time

log = core.getLogger()

# Configuration
PACKET_THRESHOLD = 20  # Max packets allowed
TIME_WINDOW = 50     # Seconds before counter resets

class DynamicBlocker(object):
    def __init__(self, connection):
        self.connection = connection
        connection.addListeners(self)
        self.stats = {}  # {mac_address: [count, last_reset_time]}
        self.blocked_macs = set()

    def _handle_PacketIn(self, event):
        packet = event.parsed
        src_mac = str(packet.src)

        # 1. Check if host is already blocked
        if src_mac in self.blocked_macs:
            return # Ignore packet

        # 2. Monitor traffic behavior [cite: 21]
        curr_time = time.time()
        if src_mac not in self.stats:
            self.stats[src_mac] = [1, curr_time]
        else:
            # Reset counter if window has passed
            if curr_time - self.stats[src_mac][1] > TIME_WINDOW:
                self.stats[src_mac] = [1, curr_time]
            else:
                self.stats[src_mac][0] += 1

        # 3. Dynamic Blocking Logic [cite: 12, 21]
        if self.stats[src_mac][0] > PACKET_THRESHOLD:
            log.warning("SUSPICIOUS ACTIVITY: Blocking host %s", src_mac)
            self.blocked_macs.add(src_mac)
            self.install_block_rule(src_mac)
            return

        # 4. Standard Learning Switch Logic (for normal traffic) [cite: 1]
        msg = of.ofp_packet_out()
        msg.data = event.ofp
        msg.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        self.connection.send(msg)

    def install_block_rule(self, mac_addr):
        """Installs a high-priority drop rule to block the host"""
        msg = of.ofp_flow_mod()
        
        # Wrap mac_addr in EthAddr() right here:
        msg.match = of.ofp_match(dl_src=EthAddr(mac_addr)) 
        
        msg.priority = 65535  # Highest priority to override normal forwarding
        msg.actions = []      # Empty actions list means DROP the packet
        msg.idle_timeout = 60 # Keep the block active for 60 seconds
        self.connection.send(msg)
        log.info("Blocking flow rule installed for MAC: %s", mac_addr)

def launch():
    def start_switch(event):
        log.info("Switch %s has connected.", dpid_to_str(event.dpid))
        DynamicBlocker(event.connection)
    core.openflow.addListenerByName("ConnectionUp", start_switch)
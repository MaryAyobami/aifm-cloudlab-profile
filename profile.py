"""Two 10-core servers connected by ConnectX-4 NIC for running AIFM."""

# Import the Portal object.
import geni.portal as portal
# Import the ProtoGENI library.
import geni.rspec.pg as pg
# Import the Emulab specific extensions.
import geni.rspec.emulab as emulab

# Create a single portal context, used for all parameters.
pc = portal.Context()

# Create a Request object to start building the RSpec.
request = pc.makeRequestRSpec()

NODE_TYPES = [
    ("xl170", "xl170"),
    ("r650", "r650"),
    ("c240g5", "c240g5"),
    ("c6525-25g", "c6525-25g"),
    ("c6525-100g", "c6525-100g"),
    ("sm110p", "sm110p"),
    ("d760-gpu", "d760-gpu"),
]

OS_IMAGES = [
    ("urn:publicid:IDN+emulab.net+image+emulab-ops//UBUNTU18-64-STD",
     "Ubuntu 18"),
    ("urn:publicid:IDN+emulab.net+image+emulab-ops//UBUNTU20-64-STD",
     "Ubuntu 20.04"),
]

nodes = []
ifaces = []

pc.defineParameter(
    "nodeType", "Physical Node Type",
    portal.ParameterType.STRING, NODE_TYPES[0][0], NODE_TYPES,
    longDescription="Node Type.")

pc.defineParameter(
    "nodeCount", "Number of Nodes",
    portal.ParameterType.INTEGER, 2,
    longDescription="AIFM needs 2 nodes")

pc.defineParameter(
    "osImage", "OS Image",
    portal.ParameterType.IMAGE, OS_IMAGES[0][0], OS_IMAGES,
    longDescription="Disk Image.")

params = pc.bindParameters()

for i in range(0, params.nodeCount):
    n = request.RawPC('node-%d' % i)
    n.routable_control_ip = True
    n.hardware_type = params.nodeType
    n.disk_image = params.osImage
    intf = n.addInterface('interface-%d' % i,
                           pg.IPv4Address('192.168.6.%d' % (i + 1), '255.255.255.0'))
    nodes.append(n)
    ifaces.append(intf)

# Link link-0
link_0 = request.LAN('link-0')
link_0.best_effort = False
link_0.bandwidth = 25000000
link_0.setNoInterSwitchLinks()
for iface in ifaces:
    link_0.addInterface(iface)

# Print the generated rspec
pc.printRequestRSpec(request)

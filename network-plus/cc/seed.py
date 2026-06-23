"""
Network+ N10-009 — full course, Domains 1-5.

Content authored for the themed-learning Flask framework. Sourced from the
CompTIA N10-009 official objectives, Professor Messer's free N10-009 video
course, Cisco Networking Academy materials, IEEE 802 working group standards,
and RFCs (791, 793, 1034/1035, 1918, 2131, 4291, 4301, 5905, 7348, 8200).
Topic organization is informed by widely cited community study notes for
N10-009 (e.g. ioritzeguileor and stephenschoettler GitHub notes) and the
older N10-007 community notes by HiroNewf; all wording here is original.

Section ids:
    s1  OSI Model & Encapsulation
    s2  Network Devices & Appliances
    s3  Ports, Protocols & Traffic Types
    s4  Cabling, Media & Transceivers
    s5  Topologies & Architectures
    s6  IPv4 Addressing & Subnetting
    s7  IPv6 Addressing
    s8  Cloud & Modern Environments
    s9  Routing Technologies
    s10 Switching Technologies
    s11 Wireless Networking
    s12 Documentation, Monitoring & Physical Ops
    s13 Disaster Recovery & High Availability
    s14 Network Services: DHCP, DNS & NTP
    s15 VPN & Remote Access
    s16 Security Fundamentals (CIA, AAA, Zero Trust)
    s17 Common Network Attacks
    s18 Hardening, Access Control & Physical Security
    s19 Troubleshooting Methodology & Tools
    s20 Common Network Issues

Never renumber existing ids — Leitner records hang off them.
"""

from .models import Concept, ConceptEdge, Misconception, Option, Question, Section, db


def seed_if_empty() -> None:
    if db.session.query(Section).count() > 0:
        return

    # ---------------------------------------------------------------------
    # 1. CONCEPTS (kebab-case ids, stable forever)
    # ---------------------------------------------------------------------
    concepts = [
        ("osi-layers",         "OSI Layers & PDUs"),
        ("encapsulation",      "Encapsulation"),
        ("troubleshooting-osi","OSI Troubleshooting Methods"),
        ("network-devices",    "Network Devices & Roles"),
        ("broadcast-domains",  "Collision & Broadcast Domains"),
        ("nas-vs-san",         "NAS vs SAN"),
        ("ids-vs-ips",         "IDS vs IPS"),
        ("port-numbers",       "Common Ports"),
        ("tcp-udp-icmp",       "TCP, UDP, ICMP"),
        ("ip-protocols",       "IP Protocol Numbers"),
        ("traffic-types",      "Unicast, Broadcast, Multicast, Anycast"),
        ("copper-cabling",     "Twisted-Pair Categories"),
        ("fiber-cabling",      "Single-Mode vs Multi-Mode Fiber"),
        ("connectors",         "Connectors & Transceivers"),
        ("poe-standards",      "Power over Ethernet"),
        ("plenum-rating",      "Plenum / Riser Cable Ratings"),
        ("topologies",         "Physical Topologies"),
        ("three-tier",         "Three-Tier Campus"),
        ("spine-leaf",         "Spine-Leaf Data Centers"),
        ("traffic-direction",  "North-South vs East-West"),
        ("mdf-idf",            "MDF / IDF Wiring Hierarchy"),
        ("ipv4-addressing",    "IPv4 Addressing"),
        ("subnetting",         "Subnetting & CIDR"),
        ("vlsm",               "VLSM"),
        ("private-ranges",     "Private & Reserved IPv4 Blocks"),
        ("apipa",              "APIPA / Link-Local IPv4"),
        ("ipv6-types",         "IPv6 Address Types"),
        ("ipv6-ndp",           "NDP / ICMPv6"),
        ("eui-64",             "EUI-64 Interface ID"),
        ("slaac",              "SLAAC & DHCPv6"),
        ("cloud-models",       "Cloud Service & Deployment Models"),
        ("cloud-networking",   "Cloud Networking (VPC/SG/NACL)"),
        ("sdn",                "Software-Defined Networking"),
        ("sd-wan-sase",        "SD-WAN, SASE, SSE"),
        ("vxlan",              "VXLAN Overlay"),
        ("zero-trust",         "Zero Trust"),
        # --- Domain 2: Routing ---
        ("static-vs-dynamic",  "Static vs Dynamic Routing"),
        ("admin-distance",     "Administrative Distance"),
        ("longest-prefix",     "Longest-Prefix Match"),
        ("rip",                "RIP"),
        ("ospf",               "OSPF"),
        ("eigrp",              "EIGRP"),
        ("bgp",                "BGP"),
        ("nat-pat",            "NAT / PAT"),
        ("fhrp",               "FHRP (HSRP/VRRP/GLBP)"),
        # --- Domain 2: Switching ---
        ("vlans",              "VLANs & 802.1Q Trunking"),
        ("native-vlan",        "Native VLAN"),
        ("stp",                "Spanning Tree (STP/RSTP)"),
        ("lacp",               "Link Aggregation (LACP)"),
        ("port-security",      "Port Security & Sticky MAC"),
        ("arp",                "ARP"),
        # --- Domain 2: Wireless ---
        ("wifi-standards",     "802.11 a/b/g/n/ac/ax/be"),
        ("wifi-channels",      "Wi-Fi Bands & Channels"),
        ("wpa3-sae",           "WPA2 vs WPA3 / SAE"),
        ("wifi-antennas",      "Antennas (Omni / Yagi / Parabolic)"),
    ]
    for cid, label in concepts:
        db.session.add(Concept(id=cid, label=label))

    # ---------------------------------------------------------------------
    # 2. MISCONCEPTIONS
    # ---------------------------------------------------------------------
    misconceptions = [
        ("switch-breaks-broadcast",
         "switches break broadcast domains",
         "Switches break <strong>collision</strong> domains, one per port, but every port "
         "remains in the same broadcast domain. Only a router (or a VLAN/L3 boundary) "
         "breaks broadcast scope."),
        ("ids-blocks-traffic",
         "IDS blocks traffic",
         "An IDS only observes (via a SPAN/tap) and alerts. The <em>P</em> in I<strong>P</strong>S "
         "is for prevention — that one sits inline and can drop."),
        ("dns-tcp-only-zone",
         "DNS is UDP only",
         "DNS uses <strong>UDP 53</strong> for normal queries but <strong>TCP 53</strong> for "
         "zone transfers and any response larger than 512 bytes."),
        ("smtp-25-only",
         "all SMTP is on port 25",
         "Server-to-server SMTP uses <strong>25</strong>, but authenticated client submission "
         "(mail clients sending) uses <strong>587</strong> (or 465 for legacy SMTPS)."),
        ("gre-encrypts",
         "GRE encrypts traffic",
         "GRE (IP protocol 47) is a tunneling encapsulation only — no confidentiality and "
         "no integrity. Pair it with IPsec when you need either."),
        ("cat6-10g-100m",
         "Cat 6 does 10 Gbps over 100 m",
         "Cat 6 reaches 10 Gbps only up to <strong>55 m</strong>. For full 100 m at 10 G, "
         "specify Cat 6a (or fiber)."),
        ("mmf-for-long",
         "multi-mode fiber for long-haul",
         "Multi-mode (LED/VCSEL) is for short runs — at 10 G it caps around 300-400 m on OM3/OM4. "
         "Long-haul links use single-mode laser fiber."),
        ("hub-and-switch-same",
         "a hub and a switch are interchangeable",
         "A hub is L1 — every port in one collision domain, half-duplex. A switch is L2, learns "
         "MACs, and gives every port its own collision domain at full duplex."),
        ("class-still-applies",
         "classful boundaries still apply",
         "Modern networks are classless (CIDR). The prefix length defines the boundary; "
         "A/B/C are historical trivia, not subnet planning."),
        ("network-broadcast-usable",
         "network and broadcast addresses are usable hosts",
         "In every prefix shorter than /31 they are reserved. Usable hosts = "
         "2<sup>host bits</sup> &minus; 2."),
        ("apipa-means-routed",
         "APIPA means the host is on the network",
         "A 169.254.x.x address is <em>self-assigned</em> because DHCP failed. The host can talk to "
         "other APIPA hosts on the same link but reaches nothing else."),
        ("ipv6-has-broadcast",
         "IPv6 still has broadcast",
         "IPv6 has <strong>no broadcast</strong>. Multicast groups (e.g., <code>ff02::1</code> "
         "all-nodes) replace it; NDP relies on these groups."),
        ("ndp-is-arp-and-can-block",
         "you can safely block all ICMPv6",
         "Blocking ICMPv6 types 133-137 kills NDP, which is mandatory for IPv6 to function. "
         "Filter ICMPv6 surgically, not wholesale."),
        ("sg-nacl-same",
         "Security Groups and NACLs are interchangeable",
         "Security Groups are <strong>stateful</strong> (return traffic implicit) and apply per "
         "instance. NACLs are <strong>stateless</strong> (must allow both directions) and apply at "
         "the subnet boundary."),
        ("waf-is-firewall",
         "a WAF replaces a network firewall",
         "A WAF inspects L7 HTTP for web attacks (SQLi, XSS). It does not replace a stateful "
         "network firewall — different layers, different jobs."),
        # --- Domain 2 ---
        ("ad-vs-metric",
         "lower metric beats higher AD",
         "Routers use <strong>administrative distance</strong> to pick between sources of the "
         "same prefix, <em>then</em> use the protocol's metric within that source. A metric "
         "from a higher-AD protocol never wins."),
        ("longest-prefix-loses",
         "best route is always the lowest AD",
         "<strong>Longest-prefix match</strong> wins first. A more specific /28 from RIP "
         "(AD 120) beats a less specific /24 from OSPF (AD 110)."),
        ("ebgp-vs-ibgp-ad",
         "all BGP has the same admin distance",
         "<strong>eBGP = 20</strong> (very trusted), <strong>iBGP = 200</strong> (least "
         "trusted of the dynamic protocols). The split keeps internal/external paths from "
         "fighting."),
        ("rip-hops-15",
         "RIP has no hop-count ceiling",
         "RIP's maximum useful metric is <strong>15 hops</strong>; 16 means unreachable. "
         "That ceiling is why RIP doesn't scale."),
        ("stp-states",
         "STP only has forwarding and blocking",
         "Classic 802.1D walks <strong>blocking &rarr; listening &rarr; learning &rarr; "
         "forwarding</strong> (with disabled as the off state). RSTP collapses these but "
         "still distinguishes discarding/learning/forwarding."),
        ("native-vlan-tagged",
         "the native VLAN is tagged",
         "On an 802.1Q trunk the <strong>native VLAN is untagged</strong>. Mismatched native "
         "VLANs on the two ends silently merge broadcast domains and trigger CDP warnings."),
        ("etherchannel-no-lacp",
         "you can bundle any random links",
         "Aggregated links must match in speed, duplex, VLAN config, and (for LACP) be in "
         "compatible modes. Mismatches err-disable the bundle."),
        ("dhcp-snooping-arp",
         "DHCP snooping stops ARP poisoning",
         "DHCP snooping defeats <em>rogue DHCP</em>. <strong>Dynamic ARP Inspection (DAI)</strong> "
         "(which leans on the snooping binding table) is what stops ARP poisoning."),
        ("2-4-overlap",
         "2.4 GHz channels 1-11 are all usable",
         "Each 2.4 GHz channel is 22 MHz wide but channels step by 5 MHz, so only "
         "<strong>1, 6, and 11</strong> don't overlap."),
        ("wifi-rate-real",
         "the advertised Wi-Fi rate is what you get",
         "9.6 Gbps (Wi-Fi 6) and 46 Gbps (Wi-Fi 7) are <strong>theoretical PHY maxes</strong> "
         "across all spatial streams and channel widths. Real throughput is a fraction."),
        ("wpa3-aes",
         "WPA3 introduced AES",
         "WPA2 already uses AES-CCMP. <strong>WPA3's headline change is SAE</strong> "
         "(Simultaneous Authentication of Equals), which replaces the WPA2 4-way handshake "
         "and defeats offline dictionary attacks."),
    ]
    for mid, label, blurb in misconceptions:
        db.session.add(Misconception(id=mid, label=label, blurb=blurb))

    # ---------------------------------------------------------------------
    # 3. SECTIONS
    # ---------------------------------------------------------------------
    db.session.add(Section(
        id="s1", num="01",
        title="OSI Model & Encapsulation",
        tagline="Seven layers, seven PDU names, one direction of flow.",
        order_index=1,
        body_html=S1_BODY,
    ))
    db.session.add(Section(
        id="s2", num="02",
        title="Network Devices & Appliances",
        tagline="Pick the right box for the job — and know what domain it breaks.",
        order_index=2,
        body_html=S2_BODY,
    ))
    db.session.add(Section(
        id="s3", num="03",
        title="Ports, Protocols & Traffic Types",
        tagline="Memorize the table; port questions are guaranteed points.",
        order_index=3,
        body_html=S3_BODY,
    ))
    db.session.add(Section(
        id="s4", num="04",
        title="Cabling, Media & Transceivers",
        tagline="100 m copper, single-mode for distance, know your PoE wattage.",
        order_index=4,
        body_html=S4_BODY,
    ))
    db.session.add(Section(
        id="s5", num="05",
        title="Topologies & Architectures",
        tagline="Physical layout vs logical layout; campus vs data center.",
        order_index=5,
        body_html=S5_BODY,
    ))
    db.session.add(Section(
        id="s6", num="06",
        title="IPv4 Addressing & Subnetting",
        tagline="The heaviest math on the exam. Practice until it's reflex.",
        order_index=6,
        body_html=S6_BODY,
    ))
    db.session.add(Section(
        id="s7", num="07",
        title="IPv6 Addressing",
        tagline="128 bits, no broadcast, NDP replaces ARP.",
        order_index=7,
        body_html=S7_BODY,
    ))
    db.session.add(Section(
        id="s8", num="08",
        title="Cloud & Modern Environments",
        tagline="Where the shared-responsibility line sits and how the underlay is virtualized.",
        order_index=8,
        body_html=S8_BODY,
    ))
    db.session.add(Section(
        id="s9", num="09",
        title="Routing Technologies",
        tagline="Static vs dynamic, AD ladder, RIP/OSPF/EIGRP/BGP, NAT/PAT, FHRP.",
        order_index=9,
        body_html=S9_BODY,
    ))
    db.session.add(Section(
        id="s10", num="10",
        title="Switching Technologies",
        tagline="VLANs, 802.1Q trunks, STP/RSTP, LACP, port security, ARP.",
        order_index=10,
        body_html=S10_BODY,
    ))
    db.session.add(Section(
        id="s11", num="11",
        title="Wireless Networking",
        tagline="802.11 a/b/g/n/ac/ax/be, bands & non-overlapping channels, WPA2 vs WPA3/SAE.",
        order_index=11,
        body_html=S11_BODY,
    ))

    db.session.flush()

    # ---------------------------------------------------------------------
    # 4. QUESTIONS — 4 per section x 8 sections = 32
    # ---------------------------------------------------------------------

    # ===== Section 1 — OSI =====
    add_mc(
        "s1q1", "s1", "osi-layers", "mc",
        prompt="Which OSI layer's PDU is called a <em>frame</em>, and which address it primarily carries?",
        exp="Layer 2 (Data Link) deals in frames and carries source/destination MAC addresses. 802.1Q VLAN tags also live here.",
        options=[
            ("Layer 2 &mdash; MAC addresses", True,
             "Correct. L2 PDU is a frame; switching uses MACs."),
            ("Layer 3 &mdash; IP addresses", False,
             "L3 PDU is a <em>packet</em> with IP headers, not a frame."),
            ("Layer 4 &mdash; port numbers", False,
             "L4 PDUs are segments (TCP) or datagrams (UDP); ports identify processes, not frames."),
            ("Layer 1 &mdash; voltages", False,
             "L1 is raw bits with no headers."),
        ],
    )
    add_mc(
        "s1q2", "s1", "troubleshooting-osi", "scn",
        prompt="A user can browse internal sites but external sites time out. A senior engineer says &ldquo;start at the top.&rdquo; Which troubleshooting approach is being used?",
        exp="Top-down OSI starts at L7 and works down — the right call when a user reports an application-level symptom.",
        options=[
            ("Top-down", True,
             "Correct. Start at the application, dig lower as evidence demands."),
            ("Bottom-up", False,
             "Bottom-up starts at the physical layer — better when you suspect cabling or link issues."),
            ("Divide and conquer", False,
             "D&amp;C splits the stack at L3 (ping/traceroute); that's not what &ldquo;start at the top&rdquo; describes."),
            ("Outside-in", False,
             "Not a recognized OSI troubleshooting method on the N10-009 exam."),
        ],
    )
    add_mc(
        "s1q3", "s1", "encapsulation", "mc",
        prompt="In what order does encapsulation add headers when an HTTP request leaves a client?",
        exp="Data moves down the stack on the sender; each layer wraps the upper-layer PDU in its own header.",
        options=[
            ("HTTP &rarr; TCP &rarr; IP &rarr; Ethernet", True,
             "Correct. Each lower layer wraps what the layer above produced."),
            ("Ethernet &rarr; IP &rarr; TCP &rarr; HTTP", False,
             "That's de-encapsulation order on the receiver, not the sender."),
            ("HTTP &rarr; IP &rarr; TCP &rarr; Ethernet", False,
             "TCP (L4) is added before IP (L3); IP wraps the TCP segment, not the other way around."),
            ("HTTP &rarr; TCP &rarr; Ethernet &rarr; IP", False,
             "Ethernet (L2) is the outermost frame; it has to be added last, not before IP."),
        ],
    )
    add_mc(
        "s1q4", "s1", "network-devices", "mc",
        prompt="Which device most clearly operates at OSI Layer 3?",
        exp="Routers forward IP packets between subnets — a Layer 3 function. L3 switches also qualify.",
        options=[
            ("Router", True,
             "Correct. Routers/L3 switches forward by IP at L3."),
            ("Unmanaged switch", False,
             "A basic switch is L2 &mdash; it forwards by MAC.",
             "hub-and-switch-same"),
            ("Hub", False,
             "A hub is L1; it just repeats bits without inspecting them."),
            ("Bridge", False,
             "Bridges are L2, conceptually a two-port switch."),
        ],
    )

    # ===== Section 2 — Devices =====
    add_mc(
        "s2q1", "s2", "broadcast-domains", "scn",
        prompt="You replace a 24-port hub with a 24-port unmanaged switch. How do collision and broadcast domains change?",
        exp="A switch breaks each port into its own collision domain but leaves the broadcast domain intact unless you add VLANs or a router.",
        options=[
            ("Collision domains increase (one per port); broadcast domain unchanged.", True,
             "Correct. Without VLANs or a router, broadcasts still reach every port."),
            ("Both collision and broadcast domains increase.", False,
             "Switches don't break broadcast domains &mdash; that requires a router or VLAN boundary.",
             "switch-breaks-broadcast"),
            ("Broadcast domain increases; collisions unchanged.", False,
             "Reversed. Switches break collisions; broadcast scope is unaffected.",
             "switch-breaks-broadcast"),
            ("Nothing changes.", False,
             "A switch absolutely separates collision domains compared to a hub.",
             "hub-and-switch-same"),
        ],
    )
    add_mc(
        "s2q2", "s2", "ids-vs-ips", "mc",
        prompt="Which statement best distinguishes an IPS from an IDS?",
        exp="An IPS is inline and can drop matching traffic. An IDS sits out-of-band (SPAN/tap) and only alerts.",
        options=[
            ("An IPS is inline and can block traffic; an IDS observes and alerts only.", True,
             "Correct. Prevention requires being in the path; detection does not."),
            ("An IPS only logs; an IDS actively blocks.", False,
             "Reversed. IDS is passive; IPS is active.",
             "ids-blocks-traffic"),
            ("They are the same device under different marketing names.", False,
             "They behave differently in production: alerts vs drops.",
             "ids-blocks-traffic"),
            ("IDS is Layer 7, IPS is Layer 3.", False,
             "Both can operate at multiple layers &mdash; the inline-vs-mirror distinction is what matters."),
        ],
    )
    add_mc(
        "s2q3", "s2", "nas-vs-san", "mc",
        prompt="Storage that presents <em>block-level</em> volumes over a dedicated high-speed network best describes&hellip;",
        exp="A SAN is block-level over a dedicated fabric (iSCSI, Fibre Channel, FCoE). NAS is file-level over the LAN (SMB/NFS).",
        options=[
            ("A SAN", True,
             "Correct. SANs expose LUNs that look like local disks to the host OS."),
            ("A NAS", False,
             "NAS is file-level (SMB/NFS) over the regular LAN."),
            ("A reverse proxy", False,
             "A reverse proxy is an HTTP/L7 device, not storage."),
            ("A WAF", False,
             "A WAF inspects HTTP traffic for web attacks; it isn't storage.",
             "waf-is-firewall"),
        ],
    )
    add_mc(
        "s2q4", "s2", "network-devices", "scn",
        prompt="An enterprise wants centralized configuration, RF management, and seamless roaming across 80 access points. Which device should be added?",
        exp="A Wireless LAN Controller (WLC) manages a fleet of lightweight APs over CAPWAP — central config, RRM, fast roaming.",
        options=[
            ("Wireless LAN Controller (WLC)", True,
             "Correct. WLCs manage many APs and coordinate RF and roaming."),
            ("Additional access points only", False,
             "More autonomous APs doesn't centralize anything &mdash; each still has its own config."),
            ("A load balancer", False,
             "Load balancers distribute application traffic; they don't manage RF or APs."),
            ("An NGFW", False,
             "An NGFW handles policy and inspection, not wireless management."),
        ],
    )

    # ===== Section 3 — Ports / Protocols =====
    add_mc(
        "s3q1", "s3", "port-numbers", "scn",
        prompt="A user can receive email but cannot send. Which port is most likely being blocked outbound on the corporate firewall?",
        exp="Sending uses SMTP — TCP 25 server-to-server or TCP 587 for authenticated client submission. Receiving uses POP3/IMAP (110/143 or 995/993).",
        options=[
            ("TCP 587 (and/or 25)", True,
             "Correct. Outbound submission is on 587 (modern) or 25 (legacy/server-to-server)."),
            ("TCP 993 (IMAPS)", False,
             "993 is mailbox retrieval &mdash; if it were blocked, the user couldn't receive either.",
             "smtp-25-only"),
            ("UDP 161 (SNMP)", False,
             "SNMP isn't involved in user mail flow."),
            ("TCP 3389 (RDP)", False,
             "RDP is Microsoft Remote Desktop, not email."),
        ],
    )
    add_mc(
        "s3q2", "s3", "port-numbers", "mc",
        prompt="DNS normally uses UDP 53. When does DNS use TCP 53?",
        exp="DNS falls back to TCP for zone transfers (AXFR/IXFR) and for any response larger than 512 bytes (common with DNSSEC).",
        options=[
            ("Zone transfers and large (>512 B) responses", True,
             "Correct. Both cases require reliable, larger transfers."),
            ("All recursive lookups", False,
             "Recursive lookups still default to UDP for speed.",
             "dns-tcp-only-zone"),
            ("Whenever the client uses Windows", False,
             "The OS doesn't pick the transport &mdash; payload size and operation do."),
            ("Never &mdash; DNS is UDP only", False,
             "DNS uses both transports by design.",
             "dns-tcp-only-zone"),
        ],
    )
    add_mc(
        "s3q3", "s3", "traffic-types", "mc",
        prompt="Which traffic type sends one packet to many <em>subscribed</em> receivers, identified by a group address?",
        exp="Multicast delivers to a joined group (224.0.0.0/4 in IPv4, ff00::/8 in IPv6); IGMP/MLD manages membership.",
        options=[
            ("Multicast", True,
             "Correct. Multicast targets only receivers that joined the group."),
            ("Broadcast", False,
             "Broadcast hits every host in the broadcast domain, joined or not.",
             "ipv6-has-broadcast"),
            ("Anycast", False,
             "Anycast routes to the nearest of many instances; it isn't group-based."),
            ("Unicast", False,
             "Unicast is one-to-one delivery."),
        ],
    )
    add_mc(
        "s3q4", "s3", "ip-protocols", "mc",
        prompt="GRE provides a tunneling protocol but is missing one major security feature commonly added by pairing it with another protocol. What is it?",
        exp="GRE (IP protocol 47) is encapsulation only — no encryption, no authentication. Pair with IPsec (ESP/AH) for confidentiality and integrity.",
        options=[
            ("Encryption (typically added with IPsec)", True,
             "Correct. GRE doesn't encrypt; IPsec adds confidentiality and integrity."),
            ("Routing capability", False,
             "GRE carries arbitrary L3 traffic &mdash; routing inside the tunnel works fine."),
            ("Fragmentation support", False,
             "GRE supports fragmentation; that's not the gap."),
            ("Compression", False,
             "Compression isn't part of the GRE/IPsec story on this exam.",
             "gre-encrypts"),
        ],
    )

    # ===== Section 4 — Cabling =====
    add_mc(
        "s4q1", "s4", "copper-cabling", "scn",
        prompt="A contractor needs to run 10 Gbps Ethernet over 90 m of unshielded copper. Which is the minimum category that comfortably meets the requirement?",
        exp="Cat 6 only reaches 10 G to 55 m. Cat 6a supports 10 G over the full 100 m and is the safe choice.",
        options=[
            ("Cat 6a", True,
             "Correct. 10 G at 100 m is Cat 6a's headline spec."),
            ("Cat 6", False,
             "Cat 6 hits 10 G only to 55 m &mdash; too short for 90 m.",
             "cat6-10g-100m"),
            ("Cat 5e", False,
             "Cat 5e maxes at 1 Gbps."),
            ("Cat 8", False,
             "Cat 8 supports 25/40 G but only to 30 m &mdash; too short for 90 m."),
        ],
    )
    add_mc(
        "s4q2", "s4", "fiber-cabling", "mc",
        prompt="Which fiber type is the right pick for a 12 km point-to-point ISP link?",
        exp="Single-mode fiber (SMF, ~9 µm core, laser source) carries signal over tens of kilometers; multi-mode is limited to a few hundred meters.",
        options=[
            ("Single-mode (SMF)", True,
             "Correct. SMF is the long-haul choice."),
            ("OM3 multi-mode", False,
             "OM3 tops out around 300 m at 10 G &mdash; far short of 12 km.",
             "mmf-for-long"),
            ("OM1 multi-mode", False,
             "OM1 is even more limited than OM3.",
             "mmf-for-long"),
            ("Cat 6a copper", False,
             "Copper is capped at 100 m end-to-end."),
        ],
    )
    add_mc(
        "s4q3", "s4", "poe-standards", "mc",
        prompt="A PTZ camera draws about 55 W. Which PoE standard does the switch need to provide?",
        exp="802.3bt Type 3 delivers up to 60 W at the source (51 W at the PD). 802.3at (PoE+) tops out at 30 W.",
        options=[
            ("802.3bt Type 3 (PoE++)", True,
             "Correct. Type 3 covers up to 60 W at the PSE."),
            ("802.3af (PoE)", False,
             "PoE provides only 15.4 W at the PSE &mdash; far short."),
            ("802.3at (PoE+)", False,
             "PoE+ is capped at 30 W; 55 W exceeds it."),
            ("802.3ad (LACP)", False,
             "802.3ad is link aggregation, not PoE."),
        ],
    )
    add_mc(
        "s4q4", "s4", "plenum-rating", "mc",
        prompt="A cable run will pass through the space above a drop ceiling that returns HVAC air. Which jacket rating is required?",
        exp="Plenum-rated (CMP) cabling is required in air-handling spaces — PVC jackets release toxic smoke when burned.",
        options=[
            ("Plenum (CMP)", True,
             "Correct. Plenum spaces require CMP-rated jackets by code."),
            ("Riser (CMR)", False,
             "Riser is for vertical runs between floors &mdash; not for plenum air spaces."),
            ("General-purpose PVC (CM/CMG)", False,
             "PVC is illegal in plenum air spaces."),
            ("Outdoor (OSP)", False,
             "OSP is for outside-plant burial or aerial use, not indoor plenum."),
        ],
    )

    # ===== Section 5 — Topologies =====
    add_mc(
        "s5q1", "s5", "spine-leaf", "scn",
        prompt="A new data center sees heavy server-to-server traffic between microservices. Which fabric architecture best fits, and why?",
        exp="Spine-leaf gives any-to-any equal-cost paths with predictable low latency — ideal for east-west microservice traffic.",
        options=[
            ("Spine-leaf &mdash; predictable, equal-cost east-west paths", True,
             "Correct. Spine-leaf was designed for this east-west pattern."),
            ("Bus &mdash; a single shared backbone is cheapest", False,
             "Bus topologies don't scale and one break takes everyone down."),
            ("Three-tier core/distribution/access &mdash; best for north-south", False,
             "Three-tier suits campus access; spine-leaf wins inside the DC."),
            ("Ring &mdash; token passing prevents collisions", False,
             "Ring is a legacy LAN topology, not used in modern data centers."),
        ],
    )
    add_mc(
        "s5q2", "s5", "topologies", "mc",
        prompt="In a full-mesh of 10 nodes, how many direct links exist?",
        exp="Full mesh requires n(n-1)/2 links — for n=10 that's 45.",
        options=[
            ("45", True,
             "Correct: 10 &times; 9 / 2 = 45."),
            ("90", False,
             "That counts each link twice (n &times; (n-1))."),
            ("20", False,
             "That'd be 2n, not the mesh count."),
            ("100", False,
             "That's n&sup2;, which counts self-links and double-counts."),
        ],
    )
    add_mc(
        "s5q3", "s5", "traffic-direction", "mc",
        prompt="Which best describes <em>east-west</em> data-center traffic?",
        exp="East-west is traffic between servers inside the data center (VM-to-VM, microservices, replication).",
        options=[
            ("Traffic between servers within the data center", True,
             "Correct. East-west = horizontal, server-to-server."),
            ("Traffic between users and the data center", False,
             "That's north-south traffic."),
            ("Traffic between two data centers across a WAN", False,
             "That's typically called inter-DC or DCI traffic."),
            ("Traffic from the data center to the Internet", False,
             "That's the northbound half of north-south."),
        ],
    )
    add_mc(
        "s5q4", "s5", "mdf-idf", "mc",
        prompt="Which structure is fed from the MDF and houses the access switches on a particular floor of a building?",
        exp="IDFs (Intermediate Distribution Frames) are floor- or zone-level wiring closets fed from the MDF.",
        options=[
            ("IDF (Intermediate Distribution Frame)", True,
             "Correct. IDFs serve a floor or zone and home-run to the MDF."),
            ("A second MDF", False,
             "A building normally has a single MDF and many IDFs."),
            ("Demarc", False,
             "The demarc is the ISP/customer handoff, not a per-floor closet."),
            ("Spine switch", False,
             "Spine switches live in DC spine-leaf fabrics, not campus IDFs."),
        ],
    )

    # ===== Section 6 — IPv4 / Subnetting =====
    add_mc(
        "s6q1", "s6", "subnetting", "scn",
        prompt="A host has IP <code>192.168.10.85</code> with mask <code>/27</code>. What are the subnet network and broadcast addresses?",
        exp="/27 = block size 32 in the last octet. 85 falls in the 64-95 block: network .64, broadcast .95.",
        options=[
            ("Network 192.168.10.64, broadcast 192.168.10.95", True,
             "Correct. Block size 32; 85 is in the 64-95 block."),
            ("Network 192.168.10.80, broadcast 192.168.10.111", False,
             "That'd be a /28 block of 16, but the prefix is /27."),
            ("Network 192.168.10.0, broadcast 192.168.10.127", False,
             "That spans a /25, not /27."),
            ("Network 192.168.10.85, broadcast 192.168.10.95", False,
             ".85 is a host &mdash; the network is the lowest address of the block.",
             "network-broadcast-usable"),
        ],
    )
    add_term(
        "s6q2", "s6", "subnetting",
        prompt="Type the command to display the IPv4 routing table on a Linux host using the modern <code>ip</code> tool.",
        exp="<code>ip route</code> (or <code>ip route show</code>) prints the kernel's routing table. The legacy <code>route -n</code> still works on older systems.",
        expected="ip route",
    )
    add_mc(
        "s6q3", "s6", "private-ranges", "mc",
        prompt="Which is <em>not</em> an RFC 1918 private range?",
        exp="RFC 1918 lists 10.0.0.0/8, 172.16.0.0/12, and 192.168.0.0/16. 169.254.0.0/16 is APIPA (link-local), defined elsewhere.",
        options=[
            ("169.254.0.0/16", True,
             "Correct &mdash; that's APIPA / link-local, not RFC 1918."),
            ("10.0.0.0/8", False,
             "This is RFC 1918."),
            ("172.16.0.0/12", False,
             "This is RFC 1918."),
            ("192.168.0.0/16", False,
             "This is RFC 1918."),
        ],
    )
    add_mc(
        "s6q4", "s6", "apipa", "scn",
        prompt="After replacing a network switch, several Windows clients show IPs in the 169.254.0.0/16 range. What is the most likely cause?",
        exp="169.254.x.x is APIPA, self-assigned when the host can't reach a DHCP server. Suspect a broken trunk/VLAN, DHCP relay, or DHCP scope exhaustion.",
        options=[
            ("The hosts can't reach a DHCP server", True,
             "Correct. APIPA is the symptom of failed DHCP &mdash; check VLAN, relay, and scope."),
            ("The clients were statically configured", False,
             "Hosts don't self-assign 169.254 statically by default; APIPA is automatic.",
             "apipa-means-routed"),
            ("The router is filtering ICMP", False,
             "ICMP filtering doesn't produce APIPA addressing."),
            ("The switch is in spanning-tree blocking", False,
             "STP blocking would drop traffic entirely; it doesn't cause APIPA specifically."),
        ],
    )

    # ===== Section 7 — IPv6 =====
    add_mc(
        "s7q1", "s7", "ipv6-types", "mc",
        prompt="Which prefix identifies an IPv6 <em>link-local</em> address?",
        exp="Link-local is fe80::/10. It's auto-configured on every IPv6 interface and required for NDP.",
        options=[
            ("fe80::/10", True,
             "Correct. Link-local scope."),
            ("2000::/3", False,
             "That's the global unicast range &mdash; Internet-routable."),
            ("fc00::/7", False,
             "That's unique-local (private), not link-local."),
            ("ff00::/8", False,
             "That's multicast."),
        ],
    )
    add_mc(
        "s7q2", "s7", "ipv6-ndp", "mc",
        prompt="Which protocol replaces ARP in IPv6?",
        exp="NDP (Neighbor Discovery Protocol) rides on ICMPv6. NS/NA messages (types 135/136) replace ARP request/reply.",
        options=[
            ("NDP (Neighbor Discovery Protocol)", True,
             "Correct. NDP uses ICMPv6 types 135/136 for NS/NA."),
            ("IGMP", False,
             "IGMP manages IPv4 multicast group membership, not address resolution."),
            ("DHCPv6", False,
             "DHCPv6 assigns addresses/options; it doesn't resolve neighbor MACs."),
            ("SLAAC", False,
             "SLAAC is a host autoconfiguration mechanism, not a neighbor resolution protocol."),
        ],
    )
    add_mc(
        "s7q3", "s7", "eui-64", "scn",
        prompt="An interface MAC is <code>00:1A:2B:3C:4D:5E</code>. Which EUI-64 interface ID is correctly derived from it?",
        exp="EUI-64: split the MAC, insert <code>FFFE</code> in the middle, flip the 7th (U/L) bit of the first byte. 00 &rarr; 02.",
        options=[
            ("021A:2BFF:FE3C:4D5E", True,
             "Correct. FFFE inserted, U/L bit flipped (00 &rarr; 02)."),
            ("001A:2BFF:FE3C:4D5E", False,
             "FFFE inserted but the U/L bit was not flipped."),
            ("021A:2B00:003C:4D5E", False,
             "EUI-64 inserts FFFE, not 0000."),
            ("001A:2B3C:4D5E:FFFE", False,
             "FFFE must be inserted in the middle, not appended."),
        ],
    )
    add_mc(
        "s7q4", "s7", "ipv6-ndp", "scn",
        prompt="After tightening a corporate firewall, IPv6 hosts lose connectivity though IPv4 still works. Which mistake is most likely?",
        exp="Blocking ICMPv6 NDP messages (types 133-137) breaks IPv6: hosts can't discover routers or resolve neighbors.",
        options=[
            ("ICMPv6 NDP (types 133-137) was blocked", True,
             "Correct. NDP is mandatory for IPv6 &mdash; don't blanket-block ICMPv6."),
            ("TCP 80 was blocked", False,
             "That would affect web only and across both stacks."),
            ("DHCPv6 was disabled", False,
             "SLAAC could still work; connectivity wouldn't fully break.",
             "ndp-is-arp-and-can-block"),
            ("IPv4 ARP was blocked", False,
             "ARP doesn't exist in IPv6, and blocking it wouldn't affect v6 at all.",
             "ndp-is-arp-and-can-block"),
        ],
    )

    # ===== Section 8 — Cloud =====
    add_mc(
        "s8q1", "s8", "cloud-models", "mc",
        prompt="In an IaaS deployment, which layer is the <em>customer</em> responsible for managing?",
        exp="In IaaS the provider manages physical, virtualization, storage, and network; the customer manages OS and everything above.",
        options=[
            ("Operating system, runtime, application, and data", True,
             "Correct. IaaS gives you a VM; you handle the OS up."),
            ("Only the application and data", False,
             "That's PaaS &mdash; the provider handles the OS for you."),
            ("Only the data", False,
             "That's closer to SaaS, where the provider manages everything except your data and config."),
            ("Nothing &mdash; the provider manages everything", False,
             "No model relieves you of all responsibility; even SaaS leaves data and IAM to you."),
        ],
    )
    add_mc(
        "s8q2", "s8", "cloud-networking", "mc",
        prompt="A cloud Security Group and a Network ACL differ primarily because&hellip;",
        exp="Security Groups are stateful and operate per instance/ENI. NACLs are stateless and operate at the subnet boundary — return traffic must be allowed explicitly.",
        options=[
            ("Security Groups are stateful; NACLs are stateless.", True,
             "Correct. That's the defining difference."),
            ("Security Groups are stateless; NACLs are stateful.", False,
             "Reversed &mdash; SGs are stateful.",
             "sg-nacl-same"),
            ("Both are stateful but Security Groups are at the subnet level.", False,
             "NACLs operate at the subnet level; SGs at the instance level.",
             "sg-nacl-same"),
            ("They are the same control with different names.", False,
             "They behave differently &mdash; state tracking and scope differ.",
             "sg-nacl-same"),
        ],
    )
    add_mc(
        "s8q3", "s8", "sdn", "mc",
        prompt="What core architectural change does Software-Defined Networking introduce?",
        exp="SDN separates the control plane (decides where to forward) from the data plane (forwards packets), centralizing control in a controller.",
        options=[
            ("Separation of the control plane from the data plane", True,
             "Correct. Centralized control + dumb fast forwarders."),
            ("Mandating IPv6 across all devices", False,
             "SDN is protocol-agnostic; it doesn't require IPv6."),
            ("Eliminating Layer 2 entirely", False,
             "SDN still uses L2/L3 building blocks &mdash; it just controls them centrally."),
            ("Replacing routing protocols with BGP only", False,
             "BGP can be part of SDN underlays (EVPN), but SDN isn't defined by BGP."),
        ],
    )
    add_mc(
        "s8q4", "s8", "sd-wan-sase", "scn",
        prompt="A company wants per-application path selection across MPLS, broadband, and LTE links at branch sites, with cloud-delivered SWG, CASB, and ZTNA bundled in. Which framework matches?",
        exp="SASE = SD-WAN + cloud-delivered security stack (SWG, CASB, ZTNA, FWaaS) at the network edge. SSE is the security half without the SD-WAN piece.",
        options=[
            ("SASE", True,
             "Correct. SASE marries SD-WAN with cloud-delivered security."),
            ("SSE only", False,
             "SSE is the security half &mdash; it doesn't include the SD-WAN piece described."),
            ("Pure Zero Trust", False,
             "Zero Trust is a principle, not a transport architecture that does per-app path selection."),
            ("Plain VPN concentrator", False,
             "A VPN concentrator doesn't provide per-app path selection or bundled SWG/CASB."),
        ],
    )

    # ===== Section 9 — Routing =====
    add_mc(
        "s9q1", "s9", "admin-distance", "mc",
        prompt="A router receives the same prefix from OSPF and from RIP. Which one ends up in the routing table by default, and why?",
        exp="Both routes are equally specific, so the router picks the one with the lower administrative distance. OSPF (110) beats RIP (120).",
        options=[
            ("OSPF, because its administrative distance (110) is lower than RIP's (120)", True,
             "Correct. AD is the first tiebreaker between routing sources."),
            ("RIP, because it has fewer hops", False,
             "Metrics from different protocols aren't compared directly; AD comes first.",
             "ad-vs-metric"),
            ("OSPF, because OSPF has a higher metric", False,
             "Higher metric is worse, not better, and AD is the deciding factor here anyway."),
            ("Whichever was learned first", False,
             "The router doesn't pick by timestamp; AD breaks the tie."),
        ],
    )
    add_mc(
        "s9q2", "s9", "longest-prefix", "scn",
        prompt="A router has these routes: <code>10.0.0.0/8</code> via OSPF (AD 110) and <code>10.1.2.0/24</code> via RIP (AD 120). Where does a packet to <code>10.1.2.55</code> get forwarded?",
        exp="Longest-prefix match wins before AD is even consulted. The /24 is more specific, so RIP's route is used.",
        options=[
            ("Out the RIP-learned /24 next-hop", True,
             "Correct. /24 is more specific than /8 &mdash; longest-prefix match wins regardless of AD."),
            ("Out the OSPF-learned /8 next-hop because OSPF has lower AD", False,
             "AD is only compared between identical prefixes. /24 is more specific than /8.",
             "longest-prefix-loses"),
            ("Dropped because the routes conflict", False,
             "Multiple routes of different lengths don't conflict &mdash; the longest match wins."),
            ("Both, via equal-cost load balancing", False,
             "ECMP requires the <em>same</em> prefix length and AD, not overlapping prefixes."),
        ],
    )
    add_mc(
        "s9q3", "s9", "bgp", "mc",
        prompt="Which routing protocol is a <em>path-vector</em> protocol used to exchange reachability between autonomous systems on the Internet?",
        exp="BGP is the inter-AS path-vector protocol of the Internet. eBGP runs between ASes (AD 20); iBGP within one AS (AD 200).",
        options=[
            ("BGP", True,
             "Correct. BGP carries AS-path attributes and is the Internet's inter-AS protocol."),
            ("OSPF", False,
             "OSPF is a link-state IGP &mdash; intra-AS, not inter-AS."),
            ("EIGRP", False,
             "EIGRP is an advanced distance-vector IGP, originally Cisco-proprietary."),
            ("RIP", False,
             "RIP is distance-vector, hop-count limited; it's not used between ASes."),
        ],
    )
    add_mc(
        "s9q4", "s9", "nat-pat", "scn",
        prompt="A home router lets 12 internal hosts share one public IP. Each outbound connection is uniquely identified by source port. Which technology is this?",
        exp="PAT (NAT overload) rewrites both the source IP and the source port so many private hosts can share one public address.",
        options=[
            ("PAT (Port Address Translation / NAT overload)", True,
             "Correct. Many-to-one address sharing using port distinctiveness."),
            ("Static NAT", False,
             "Static NAT is a fixed one-to-one mapping, not many-to-one."),
            ("Dynamic NAT", False,
             "Dynamic NAT is many-to-many from a pool; it doesn't reuse a single address with port rewriting."),
            ("Proxy ARP", False,
             "Proxy ARP answers ARP requests for hosts on a different segment; not NAT."),
        ],
    )
    add_mc(
        "s9q5", "s9", "fhrp", "scn",
        prompt="Two routers share a virtual gateway IP so end hosts keep one default gateway even if a router dies. Which family of protocols does this?",
        exp="First Hop Redundancy Protocols (FHRP) include HSRP and GLBP (Cisco) and VRRP (open standard). They share a virtual IP/MAC between routers.",
        options=[
            ("FHRP (HSRP / VRRP / GLBP)", True,
             "Correct. All three present a virtual gateway to the LAN."),
            ("LACP", False,
             "LACP bundles links into one logical interface; it doesn't share a gateway IP between routers."),
            ("STP", False,
             "STP prevents L2 loops on switches; not gateway redundancy."),
            ("ARP", False,
             "ARP resolves IP to MAC; it doesn't provide gateway redundancy."),
        ],
    )

    # ===== Section 10 — Switching =====
    add_mc(
        "s10q1", "s10", "vlans", "mc",
        prompt="How many bytes does an 802.1Q VLAN tag add to an Ethernet frame, and where is it inserted?",
        exp="802.1Q inserts a 4-byte tag between the source MAC and the EtherType. It carries 12 bits of VLAN ID (4094 usable IDs), 3 PCP bits, and 1 DEI bit.",
        options=[
            ("4 bytes, after the source MAC field", True,
             "Correct. 4-byte tag, recomputing the FCS afterward."),
            ("2 bytes, before the destination MAC", False,
             "The tag is 4 bytes and never goes before the destination MAC."),
            ("8 bytes, in the Ethernet trailer", False,
             "Trailers carry the FCS; tags go in the header region."),
            ("0 bytes &mdash; the VLAN is encoded in the FCS", False,
             "The FCS is a CRC, not a VLAN encoding."),
        ],
    )
    add_mc(
        "s10q2", "s10", "native-vlan", "scn",
        prompt="A trunk between two switches drops VLAN 1 traffic and logs a CDP native-VLAN mismatch. The two ports were configured with different native VLAN ids. What is the safest fix?",
        exp="The native VLAN must match on both ends of an 802.1Q trunk and is carried untagged. Mismatches merge broadcast domains and trigger warnings.",
        options=[
            ("Match the native VLAN on both ends (and pick something other than VLAN 1)", True,
             "Correct. Match them, and use a dedicated unused VLAN for native to avoid VLAN-hopping."),
            ("Tag the native VLAN on one side only", False,
             "Native VLAN is untagged by definition &mdash; tagging only one side won't make them agree.",
             "native-vlan-tagged"),
            ("Disable 802.1Q on the trunk", False,
             "Disabling trunking removes the multi-VLAN capability the trunk exists for."),
            ("Increase the MTU on both ports", False,
             "MTU has nothing to do with native VLAN mismatches."),
        ],
    )
    add_mc(
        "s10q3", "s10", "stp", "mc",
        prompt="In classic 802.1D Spanning Tree, list the port states an interface transitions through before forwarding.",
        exp="Classic 802.1D walks blocking &rarr; listening &rarr; learning &rarr; forwarding. RSTP (802.1w) collapses these for faster convergence (typically discarding &rarr; learning &rarr; forwarding).",
        options=[
            ("Blocking &rarr; Listening &rarr; Learning &rarr; Forwarding", True,
             "Correct. That's the canonical 802.1D progression (Disabled is the off state)."),
            ("Listening &rarr; Forwarding", False,
             "Skips Learning &mdash; not how STP avoids loops while populating MAC tables.",
             "stp-states"),
            ("Forwarding &rarr; Blocking &rarr; Listening", False,
             "Wrong direction; ports come up into Blocking first."),
            ("Discarding &rarr; Forwarding (RSTP only)", False,
             "RSTP still has a Learning state; it just transitions faster than 802.1D.",
             "stp-states"),
        ],
    )
    add_mc(
        "s10q4", "s10", "lacp", "scn",
        prompt="You want to bundle four 1 Gbps links between two switches so the bundle survives a single link failure and gets ~4 Gbps of aggregate throughput. Which open standard do you configure?",
        exp="LACP (802.3ad) is the vendor-neutral link-aggregation protocol. PAgP is Cisco-only. Static \"channel-group on\" mode skips negotiation and is fragile.",
        options=[
            ("LACP (802.3ad)", True,
             "Correct. LACP is the open IEEE standard for dynamic link aggregation."),
            ("PAgP", False,
             "PAgP is Cisco-proprietary; LACP is the open standard."),
            ("STP", False,
             "STP would block redundant links, not aggregate them."),
            ("HSRP", False,
             "HSRP is gateway redundancy, not switch-to-switch aggregation."),
        ],
    )
    add_mc(
        "s10q5", "s10", "port-security", "mc",
        prompt="Which port-security violation mode is the default on Cisco switches, and what does it do?",
        exp="The default is <code>shutdown</code> &mdash; on violation, the port is err-disabled and stops forwarding entirely. <code>protect</code> silently drops; <code>restrict</code> drops and logs.",
        options=[
            ("shutdown &mdash; err-disables the port", True,
             "Correct. The port goes into err-disabled state until manually reset (or auto-recovered)."),
            ("protect &mdash; allows traffic but logs", False,
             "Reversed &mdash; protect silently drops and does <em>not</em> log."),
            ("restrict &mdash; allows traffic but logs", False,
             "Restrict drops violating frames and logs; it doesn't allow them."),
            ("no-op &mdash; just increments a counter", False,
             "There is no \"no-op\" mode; the three modes are protect/restrict/shutdown."),
        ],
    )

    # ===== Section 11 — Wireless =====
    add_mc(
        "s11q1", "s11", "wifi-channels", "mc",
        prompt="On the 2.4 GHz band, which channels are commonly considered the non-overlapping set in North America?",
        exp="2.4 GHz channels are 22 MHz wide but spaced 5 MHz apart, so only 1, 6, and 11 don't overlap.",
        options=[
            ("1, 6, 11", True,
             "Correct. Standard non-overlapping plan for 2.4 GHz."),
            ("1, 4, 7, 10", False,
             "Channels spaced by 3 overlap heavily.",
             "2-4-overlap"),
            ("1, 5, 9, 13", False,
             "Channel 13 isn't usable in North America; even 1/5/9 overlap.",
             "2-4-overlap"),
            ("All channels 1-11", False,
             "All 11 channels overlap &mdash; that's why we have to pick the 1/6/11 set.",
             "2-4-overlap"),
        ],
    )
    add_mc(
        "s11q2", "s11", "wifi-standards", "mc",
        prompt="Which 802.11 amendment adds support for the <strong>6 GHz</strong> band and is marketed as Wi-Fi 6E?",
        exp="802.11ax = Wi-Fi 6. With 6 GHz operation it's branded Wi-Fi 6E. 802.11be = Wi-Fi 7 also uses 6 GHz, but the question specifies 6E.",
        options=[
            ("802.11ax (Wi-Fi 6 / 6E)", True,
             "Correct. ax operates in 2.4 / 5 / 6 GHz; the 6 GHz operation is the &ldquo;E&rdquo;."),
            ("802.11ac (Wi-Fi 5)", False,
             "ac is 5 GHz only, no 6 GHz."),
            ("802.11n (Wi-Fi 4)", False,
             "n operates in 2.4 and 5 GHz, not 6 GHz."),
            ("802.11g", False,
             "g is 2.4 GHz only."),
        ],
    )
    add_mc(
        "s11q3", "s11", "wpa3-sae", "mc",
        prompt="Which headline security improvement does WPA3 introduce over WPA2-Personal?",
        exp="WPA3-Personal replaces the WPA2 4-way PSK handshake with SAE (Simultaneous Authentication of Equals / Dragonfly), defeating offline dictionary attacks.",
        options=[
            ("SAE replaces the PSK 4-way handshake", True,
             "Correct. SAE is the defining WPA3-Personal change."),
            ("It introduces AES encryption", False,
             "WPA2 already uses AES-CCMP; AES isn't new in WPA3.",
             "wpa3-aes"),
            ("It eliminates the need for a passphrase", False,
             "WPA3-Personal still uses a passphrase; SAE makes it resistant to offline cracking."),
            ("It uses RC4 instead of AES", False,
             "RC4 is what broken WEP used; WPA3 is more secure, not less."),
        ],
    )
    add_mc(
        "s11q4", "s11", "wifi-standards", "mc",
        prompt="Wi-Fi 7 (802.11be) introduces <strong>MLO</strong>. What does MLO do?",
        exp="Multi-Link Operation lets a single client/AP use multiple bands (e.g., 5 GHz + 6 GHz) simultaneously for one association &mdash; lower latency, more bandwidth.",
        options=[
            ("Multi-Link Operation &mdash; aggregate multiple bands for one session", True,
             "Correct. MLO is Wi-Fi 7's headline feature alongside 320 MHz channels and 4096-QAM."),
            ("Mandatory 256-QAM", False,
             "Wi-Fi 7 uses 4096-QAM (4K-QAM); 256-QAM was Wi-Fi 5."),
            ("Drops support for 2.4 GHz", False,
             "Wi-Fi 7 still supports 2.4 GHz."),
            ("Removes encryption to save battery", False,
             "Wi-Fi 7 doesn't drop encryption; WPA3 is required."),
        ],
    )
    add_mc(
        "s11q5", "s11", "wifi-antennas", "scn",
        prompt="You need a focused long-distance wireless link between two buildings about 800 m apart. Which antenna type fits best at each end?",
        exp="Directional antennas (Yagi or parabolic dish) concentrate the RF energy in one direction, achieving longer distance and better SNR than omnidirectional antennas.",
        options=[
            ("Parabolic (or high-gain Yagi) directional antennas", True,
             "Correct. Directional antennas are the right pick for point-to-point links."),
            ("Omnidirectional dipoles on both ends", False,
             "Omnis radiate in 360 degrees; energy is wasted everywhere except the path you want."),
            ("Patch antennas pointed straight up", False,
             "Patches are mildly directional but pointing up won't bridge two buildings."),
            ("No antennas &mdash; just stronger transmitters", False,
             "Without antenna gain you waste RF in all directions and may exceed regulatory EIRP."),
        ],
    )

    # ---------------------------------------------------------------------
    # 5. PREREQUISITE EDGES (concept builds on prereq)
    # ---------------------------------------------------------------------
    edges = [
        ("encapsulation",       "osi-layers"),
        ("troubleshooting-osi", "osi-layers"),
        ("network-devices",     "osi-layers"),
        ("broadcast-domains",   "network-devices"),
        ("ids-vs-ips",          "network-devices"),
        ("nas-vs-san",          "network-devices"),
        ("port-numbers",        "tcp-udp-icmp"),
        ("ip-protocols",        "tcp-udp-icmp"),
        ("traffic-types",       "ipv4-addressing"),
        ("connectors",          "fiber-cabling"),
        ("connectors",          "copper-cabling"),
        ("poe-standards",       "copper-cabling"),
        ("plenum-rating",       "copper-cabling"),
        ("three-tier",          "topologies"),
        ("spine-leaf",          "topologies"),
        ("traffic-direction",   "spine-leaf"),
        ("mdf-idf",             "three-tier"),
        ("subnetting",          "ipv4-addressing"),
        ("vlsm",                "subnetting"),
        ("private-ranges",      "ipv4-addressing"),
        ("apipa",               "private-ranges"),
        ("ipv6-types",          "ipv4-addressing"),
        ("ipv6-ndp",            "ipv6-types"),
        ("eui-64",              "ipv6-types"),
        ("slaac",               "ipv6-ndp"),
        ("cloud-networking",    "cloud-models"),
        ("sdn",                 "cloud-networking"),
        ("sd-wan-sase",         "sdn"),
        ("sd-wan-sase",         "zero-trust"),
        ("vxlan",               "spine-leaf"),
        # --- Domain 2 ---
        ("static-vs-dynamic",   "ipv4-addressing"),
        ("admin-distance",      "static-vs-dynamic"),
        ("longest-prefix",      "subnetting"),
        ("longest-prefix",      "admin-distance"),
        ("rip",                 "static-vs-dynamic"),
        ("ospf",                "static-vs-dynamic"),
        ("eigrp",               "static-vs-dynamic"),
        ("bgp",                 "static-vs-dynamic"),
        ("nat-pat",             "ipv4-addressing"),
        ("nat-pat",             "private-ranges"),
        ("fhrp",                "static-vs-dynamic"),
        ("vlans",               "broadcast-domains"),
        ("native-vlan",         "vlans"),
        ("stp",                 "vlans"),
        ("lacp",                "vlans"),
        ("port-security",       "vlans"),
        ("arp",                 "osi-layers"),
        ("wifi-standards",      "network-devices"),
        ("wifi-channels",       "wifi-standards"),
        ("wpa3-sae",            "wifi-standards"),
        ("wifi-antennas",       "wifi-standards"),
    ]
    for cid, prereq in edges:
        db.session.add(ConceptEdge(concept_id=cid, prereq_id=prereq))

    db.session.commit()


# ----------------------------------------------------------------------------
# Helpers — keep these as-is; they translate friendly tuples into ORM rows.
# ----------------------------------------------------------------------------

def add_mc(qid, sec, concept, qtype, prompt, exp, options):
    db.session.add(
        Question(
            id=qid, section_id=sec, concept_id=concept, qtype=qtype,
            prompt_html=prompt, explanation_html=exp,
        )
    )
    for i, opt in enumerate(options):
        text, ok, fb = opt[0], opt[1], opt[2]
        misc = opt[3] if len(opt) > 3 else None
        db.session.add(
            Option(
                question_id=qid, text_html=text, is_correct=ok,
                feedback_html=fb, order_index=i, misconception_id=misc,
            )
        )


def add_term(qid, sec, concept, prompt, exp, expected, term_prompt="you@cc:~$"):
    db.session.add(
        Question(
            id=qid, section_id=sec, concept_id=concept, qtype="term",
            prompt_html=prompt, explanation_html=exp,
            expected_cmd=expected, term_prompt=term_prompt,
        )
    )


def add_hotspot(qid, sec, concept, prompt, exp, image_path, regions):
    db.session.add(
        Question(
            id=qid, section_id=sec, concept_id=concept, qtype="hotspot",
            prompt_html=prompt, explanation_html=exp, image_path=image_path,
        )
    )
    for i, r in enumerate(regions):
        label, ok, fb, x, y, w, h = r[:7]
        misc = r[7] if len(r) > 7 else None
        db.session.add(
            Option(
                question_id=qid, text_html=label, is_correct=ok, feedback_html=fb,
                order_index=i, misconception_id=misc,
                region_x=x, region_y=y, region_w=w, region_h=h,
            )
        )


# =====================================================================
# Section body HTML (each section's teaching content)
# =====================================================================

VISUAL_AID = (
    '<figure class="diagram visual-aid">'
    '<iframe src="/static/aids/domain1.html#aid-{n}" '
    'style="width:100%;height:{h}px;border:1px solid #2a3346;border-radius:12px;'
    'background:#f1efe9;display:block;" loading="lazy" '
    'title="{title}"></iframe>'
    '<figcaption>Interactive visual aid &middot; '
    '<a href="/static/aids/domain1.html#aid-{n}" target="_blank" rel="noopener">'
    'open in new tab &nearr;</a></figcaption>'
    '</figure>'
)


S1_BODY = """
<p>The <strong>OSI model</strong> is a conceptual stack that breaks a network conversation into
seven layers. Each layer has its own job, its own protocol data unit (PDU), and its own
troubleshooting tools. Even though TCP/IP is what actually runs on the wire, the exam
expects you to think and diagnose <em>in OSI terms</em>.</p>

""" + VISUAL_AID.format(n=1, h=820, title="OSI Encapsulation -- End to End") + """

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>Naming the layer pins down the right tool. A &ldquo;the network is down&rdquo; complaint
  becomes testable: cable lights (L1), <code>ip a</code> + <code>ip route</code> (L3),
  <code>curl -v</code> (L7). Without layers, you're guessing.</p>
</div>

<h3>The seven layers (top-down)</h3>
<table class="tbl">
  <thead><tr><th>L</th><th>Name</th><th>PDU</th><th>Examples</th><th>Devices</th></tr></thead>
  <tbody>
    <tr><td>7</td><td>Application</td><td>Data</td><td>HTTP, DNS, SMTP, FTP, SSH</td><td>app gateways, WAFs</td></tr>
    <tr><td>6</td><td>Presentation</td><td>Data</td><td>TLS, JPEG, ASCII, compression</td><td>(software)</td></tr>
    <tr><td>5</td><td>Session</td><td>Data</td><td>NetBIOS, RPC, session tokens</td><td>(software)</td></tr>
    <tr><td>4</td><td>Transport</td><td>Segment (TCP) / Datagram (UDP)</td><td>TCP, UDP, ports</td><td>L4 LB, stateful firewall</td></tr>
    <tr><td>3</td><td>Network</td><td>Packet</td><td>IPv4, IPv6, ICMP, routing</td><td>router, L3 switch</td></tr>
    <tr><td>2</td><td>Data Link</td><td>Frame</td><td>Ethernet, 802.1Q, MAC, ARP</td><td>switch, bridge, NIC, AP</td></tr>
    <tr><td>1</td><td>Physical</td><td>Bits</td><td>copper, fiber, RF, voltages</td><td>hub, repeater, cables, transceivers</td></tr>
  </tbody>
</table>

<p><strong>Mnemonics:</strong> top-down &mdash; <em>All People Seem To Need Data Processing</em>;
bottom-up &mdash; <em>Please Do Not Throw Sausage Pizza Away</em>.</p>

<h3>Encapsulation</h3>
<p>As data moves <em>down</em> the stack on the sender, each layer prepends its own header
(L2 also adds a trailer/FCS). On the receiver, each layer strips its own header on the way
<em>up</em>. A single browser click becomes:</p>

<div class="term">
  <div class="term-bar">
    <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
    <span class="lbl">on the wire</span>
  </div>
<pre>[ Ethernet header | IP header | TCP header | HTTP payload | FCS ]</pre>
</div>
<div class="breakdown">
  <div class="bd-title">Frame Breakdown</div>
  <dl>
    <dt>Ethernet header</dt><dd>Source/destination MAC; 802.1Q VLAN tag if trunked.</dd>
    <dt>IP header</dt><dd>Source/destination IP; TTL; upper-layer protocol number.</dd>
    <dt>TCP header</dt><dd>Source/destination port; sequence/ACK numbers; flags.</dd>
    <dt>HTTP payload</dt><dd>The actual GET/POST and body.</dd>
    <dt>FCS</dt><dd>Frame check sequence &mdash; L2 integrity check.</dd>
  </dl>
</div>

<h3>OSI vs TCP/IP</h3>
<p>The TCP/IP model collapses OSI into four layers: <em>Link</em> (1+2), <em>Internet</em> (3),
<em>Transport</em> (4), <em>Application</em> (5+6+7). The exam uses OSI numbering when it talks
about layers, so train in OSI.</p>

<div class="callout do">
  <div class="c-label">Do this</div>
  <p>Pick a side. <strong>Bottom-up</strong> when symptoms point at the wire (link lights,
  flapping interface). <strong>Top-down</strong> when the user names an application.
  <strong>Divide and conquer</strong> splits the stack at L3 with <code>ping</code> /
  <code>traceroute</code>.</p>
</div>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p>Switch is L2, router is L3 &mdash; but a <em>multilayer (L3) switch</em> does both. ARP
  straddles L2/L3 because it maps an L3 IP to an L2 MAC. And TLS is usually placed at
  <strong>L6 (Presentation)</strong> on the exam, even though it functionally rides on L4.</p>
</div>
"""

S2_BODY = """
<p>Each network device exists for one reason, and one reason only: to move frames or packets
faster, safer, or smarter than the layer below it. The exam wants you to know which device
goes at which layer, which domains each one breaks, and what its purpose-built cousins do.</p>

""" + VISUAL_AID.format(n=2, h=560, title="Where Each Device Lives -- Devices by OSI Layer") + """

<h3>Layer 1-3 building blocks</h3>
<ul>
  <li><strong>Hub (L1)</strong> &mdash; dumb repeater. One collision domain, one broadcast
  domain, half-duplex. Effectively obsolete; the concept still gets tested.</li>
  <li><strong>Switch (L2)</strong> &mdash; learns MAC &harr; port mappings into a CAM/MAC
  address table and forwards frames to a single port. <em>Breaks collision domains</em> (one
  per port) but <em>not broadcast domains</em>.</li>
  <li><strong>Router (L3)</strong> &mdash; forwards packets between IP subnets via a routing
  table. <em>Breaks broadcast domains</em>. The default gateway for every host.</li>
  <li><strong>Multilayer switch / L3 switch</strong> &mdash; switching ASIC plus routing. Very
  fast inter-VLAN routing without an external &ldquo;router-on-a-stick&rdquo;.</li>
  <li><strong>Bridge</strong> &mdash; historical L2 device that joined two segments;
  conceptually a 2-port switch.</li>
  <li><strong>Repeater</strong> &mdash; regenerates an L1 signal to extend distance.</li>
</ul>

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>Only routers (and VLAN/L3 boundaries) break broadcast domains. Adding a switch never
  reduces broadcast scope, no matter how many ports it has. That single rule answers a
  surprising number of exam scenarios.</p>
</div>

<h3>Wireless</h3>
<ul>
  <li><strong>Access Point (AP)</strong> &mdash; bridges 802.11 wireless clients to the wired
  LAN at L2.</li>
  <li><strong>Wireless LAN Controller (WLC)</strong> &mdash; centralized brain that manages
  many lightweight APs (config, channel/power, fast roaming, RF heatmaps) over CAPWAP.</li>
</ul>

<h3>Security appliances</h3>
<ul>
  <li><strong>Firewall</strong> &mdash; policy enforcement at L3/L4 (stateful) or L7 (NGFW).</li>
  <li><strong>NGFW</strong> &mdash; adds DPI, application identity, IDS/IPS, user identity,
  and TLS inspection.</li>
  <li><strong>WAF</strong> &mdash; L7 reverse proxy that inspects HTTP requests for SQLi/XSS/etc.
  Required for PCI DSS on public web apps.</li>
  <li><strong>IDS vs IPS</strong> &mdash; IDS observes a SPAN/tap and alerts; IPS sits inline
  and can drop. Detection vs prevention.</li>
  <li><strong>Proxy</strong> &mdash; forward proxy hides clients from servers (content
  filtering, caching); reverse proxy hides servers from clients (TLS termination, load
  distribution).</li>
  <li><strong>VPN concentrator</strong> &mdash; terminates site-to-site or remote-access
  tunnels.</li>
</ul>

<h3>Traffic management</h3>
<ul>
  <li><strong>Load balancer</strong> &mdash; distributes connections across a server pool. L4
  LBs hash by IP/port; L7 LBs read URLs and HTTP headers. Methods: round-robin, least
  connections, weighted, source-IP affinity.</li>
</ul>

<h3>Storage &mdash; NAS vs SAN</h3>
<table class="tbl">
  <thead><tr><th></th><th>NAS</th><th>SAN</th></tr></thead>
  <tbody>
    <tr><td>Access</td><td><strong>File-level</strong> (SMB, NFS)</td><td><strong>Block-level</strong> (iSCSI, FC, FCoE)</td></tr>
    <tr><td>Network</td><td>Shares the LAN</td><td>Dedicated storage fabric</td></tr>
    <tr><td>Looks like</td><td>A file share</td><td>A local disk to the OS</td></tr>
    <tr><td>Typical use</td><td>User home dirs, group shares</td><td>VMs, databases, high-IOPS workloads</td></tr>
  </tbody>
</table>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p>A WAF doesn't replace a stateful network firewall. They sit at different layers and look
  for different things &mdash; deploy both for a public web app.</p>
</div>
"""

S3_BODY = """
<p>Port questions are guaranteed points on this exam. There are three lists to memorize: the
TCP/UDP port table, the IP protocol numbers, and the four traffic-delivery types.</p>

<h3>The N10-009 port table</h3>
<table class="tbl">
  <thead><tr><th>Port</th><th>Proto</th><th>Service</th><th>Note</th></tr></thead>
  <tbody>
    <tr><td>20 / 21</td><td>TCP</td><td>FTP (data / control)</td><td>plaintext</td></tr>
    <tr><td>22</td><td>TCP</td><td>SSH, SCP, SFTP</td><td>encrypted shell + file transfer</td></tr>
    <tr><td>23</td><td>TCP</td><td>Telnet</td><td>plaintext &mdash; replace with SSH</td></tr>
    <tr><td>25</td><td>TCP</td><td>SMTP</td><td>server-to-server mail</td></tr>
    <tr><td>53</td><td>UDP/TCP</td><td>DNS</td><td>UDP for queries; TCP for zone transfers and large responses</td></tr>
    <tr><td>67 / 68</td><td>UDP</td><td>DHCP (server / client)</td><td>broadcast on the local segment</td></tr>
    <tr><td>69</td><td>UDP</td><td>TFTP</td><td>simple file transfer, no auth</td></tr>
    <tr><td>80</td><td>TCP</td><td>HTTP</td><td>plaintext web</td></tr>
    <tr><td>110 / 143</td><td>TCP</td><td>POP3 / IMAP</td><td>mail retrieval</td></tr>
    <tr><td>123</td><td>UDP</td><td>NTP</td><td>time sync</td></tr>
    <tr><td>161 / 162</td><td>UDP</td><td>SNMP poll / trap</td><td>v3 only is encrypted</td></tr>
    <tr><td>389 / 636</td><td>TCP</td><td>LDAP / LDAPS</td><td>directory</td></tr>
    <tr><td>443</td><td>TCP</td><td>HTTPS</td><td>HTTP over TLS</td></tr>
    <tr><td>445</td><td>TCP</td><td>SMB</td><td>Windows file/printer sharing</td></tr>
    <tr><td>514</td><td>UDP</td><td>syslog</td><td>log shipping</td></tr>
    <tr><td>587</td><td>TCP</td><td>SMTP submission</td><td>authenticated client &rarr; server (with STARTTLS)</td></tr>
    <tr><td>993 / 995</td><td>TCP</td><td>IMAPS / POP3S</td><td>TLS-wrapped retrieval</td></tr>
    <tr><td>1433 / 1521 / 3306</td><td>TCP</td><td>MS-SQL / Oracle / MySQL</td><td>databases</td></tr>
    <tr><td>3389</td><td>TCP</td><td>RDP</td><td>Microsoft Remote Desktop</td></tr>
    <tr><td>5060 / 5061</td><td>TCP/UDP</td><td>SIP / SIP-TLS</td><td>VoIP signaling</td></tr>
  </tbody>
</table>

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>The fastest path to a passing score is a port table you can recall under pressure. Most
  port questions on the exam are scenario-shaped &mdash; &ldquo;user can do X but not Y&rdquo;
  &mdash; and they hinge on knowing the port the user needs.</p>
</div>

<h3>IP protocol numbers (not ports)</h3>
<p>Carried in the IP header's protocol field, not in TCP/UDP:</p>
<ul>
  <li><code>1</code> ICMP &middot; <code>6</code> TCP &middot; <code>17</code> UDP &middot;
      <code>41</code> IPv6-in-IPv4 &middot; <code>47</code> GRE &middot;
      <code>50</code> ESP &middot; <code>51</code> AH &middot; <code>89</code> OSPF</li>
</ul>

<h3>TCP vs UDP vs ICMP</h3>
<table class="tbl">
  <thead><tr><th></th><th>TCP</th><th>UDP</th><th>ICMP</th></tr></thead>
  <tbody>
    <tr><td>Connection</td><td>3-way handshake (SYN/SYN-ACK/ACK)</td><td>connectionless</td><td>n/a (control)</td></tr>
    <tr><td>Reliability</td><td>guaranteed, ordered, retransmitted</td><td>best effort</td><td>n/a</td></tr>
    <tr><td>Overhead</td><td>higher</td><td>low</td><td>low</td></tr>
    <tr><td>Examples</td><td>HTTP, SSH, SMTP</td><td>DNS, DHCP, VoIP RTP, TFTP</td><td>ping, traceroute, MTU discovery</td></tr>
  </tbody>
</table>

<h3>Traffic delivery types</h3>

""" + VISUAL_AID.format(n=4, h=620, title="Traffic Delivery Types -- unicast, broadcast, multicast, anycast") + """

<ul>
  <li><strong>Unicast</strong> &mdash; one sender &rarr; one receiver (most traffic).</li>
  <li><strong>Broadcast</strong> &mdash; one sender &rarr; every host in the broadcast domain.
  IPv4 only (<code>255.255.255.255</code> or the subnet broadcast). <em>IPv6 has no broadcast.</em></li>
  <li><strong>Multicast</strong> &mdash; one sender &rarr; a joined group (224.0.0.0/4 in IPv4,
  <code>ff00::/8</code> in IPv6). IGMP/MLD manages membership.</li>
  <li><strong>Anycast</strong> &mdash; one address advertised from many locations; routing
  delivers to the nearest. Used by root DNS, CDNs, public resolvers like 1.1.1.1 / 8.8.8.8.</li>
</ul>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p>SMTP server-to-server uses <strong>25</strong>; authenticated client submission uses
  <strong>587</strong>. DNS uses <strong>UDP 53</strong> normally, <strong>TCP 53</strong> for
  zone transfers (AXFR/IXFR) or responses larger than 512 B (DNSSEC).</p>
</div>

<div class="callout warn">
  <div class="c-label">Don't</div>
  <p>Don't ship Telnet or plain FTP across an untrusted network. Replace with SSH (22) and
  SFTP/SCP &mdash; same port, encrypted.</p>
</div>
"""

S4_BODY = """
<p>The physical layer is unforgiving. Pick the wrong copper category, the wrong fiber type,
or the wrong PoE class and the link simply won't work &mdash; or worse, works at degraded
speed in ways that show up later as performance complaints.</p>

<h3>Twisted-pair copper categories</h3>
<table class="tbl">
  <thead><tr><th>Category</th><th>Max speed</th><th>Distance</th><th>Bandwidth</th><th>Note</th></tr></thead>
  <tbody>
    <tr><td>Cat 5e</td><td>1 Gbps</td><td>100 m</td><td>100 MHz</td><td>baseline modern minimum</td></tr>
    <tr><td>Cat 6</td><td>10 Gbps</td><td><strong>55 m</strong> at 10 G / 100 m at 1 G</td><td>250 MHz</td><td>shorter at 10 G</td></tr>
    <tr><td>Cat 6a</td><td>10 Gbps</td><td>100 m</td><td>500 MHz</td><td>shielded versions common</td></tr>
    <tr><td>Cat 7</td><td>10 Gbps</td><td>100 m</td><td>600 MHz</td><td>uses GG45/TERA, <em>not TIA-recognized</em></td></tr>
    <tr><td>Cat 8</td><td>25 / 40 Gbps</td><td><strong>30 m</strong></td><td>2000 MHz</td><td>data-center short runs</td></tr>
  </tbody>
</table>
<p>The generic rule: <strong>100 m maximum</strong> for twisted-pair Ethernet end-to-end
(including patch cords).</p>

<h3>Pinout, wiring, plenum</h3>
<ul>
  <li><strong>T568A vs T568B</strong> &mdash; both work; pick one and stay consistent. Same on
  both ends = straight-through. Different = crossover (rare today; Auto-MDIX handles it).</li>
  <li><strong>Straight-through</strong>: PC &harr; switch. <strong>Crossover</strong>: switch
  &harr; switch or PC &harr; PC (legacy).</li>
  <li><strong>Plenum (CMP)</strong> &mdash; fire-rated jacket required in air-handling spaces
  above drop ceilings. <strong>Riser (CMR)</strong> &mdash; vertical between floors. Non-plenum
  PVC is cheaper but illegal in plenum spaces.</li>
  <li><strong>UTP vs STP</strong> &mdash; STP adds shielding for high-EMI environments;
  requires a bonded ground.</li>
  <li><strong>DAC (Direct-Attach Copper)</strong> &mdash; twinax cable with fixed SFP+/QSFP
  ends for short rack-to-rack 10/40/100 G links.</li>
</ul>

<h3>Fiber</h3>
<table class="tbl">
  <thead><tr><th></th><th>Single-Mode (SMF)</th><th>Multi-Mode (MMF)</th></tr></thead>
  <tbody>
    <tr><td>Core</td><td>~9 &micro;m</td><td>50 / 62.5 &micro;m</td></tr>
    <tr><td>Source</td><td>laser</td><td>LED / VCSEL</td></tr>
    <tr><td>Distance</td><td>tens of km (WAN/MAN)</td><td>up to ~400 m at 10 G (OM3/OM4)</td></tr>
    <tr><td>Jacket</td><td>yellow</td><td>aqua (OM3/OM4), orange (OM1/2)</td></tr>
  </tbody>
</table>

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>Distance is what differentiates the fiber types. If a question says &ldquo;12 km&rdquo;
  the answer is single-mode; if it says &ldquo;datacenter rack-to-rack 100 m&rdquo; the answer
  is multi-mode (or DAC).</p>
</div>

<h3>Connectors</h3>
<ul>
  <li><strong>Fiber</strong> &mdash; <em>LC</em> (small, push/pull, most common today),
  <em>SC</em> (square, snap), <em>ST</em> (round, bayonet, legacy),
  <em>MPO/MTP</em> (multi-fiber ribbon for 40/100/400 G breakouts).</li>
  <li><strong>Copper</strong> &mdash; <em>RJ45</em> (Ethernet), <em>RJ11</em> (POTS),
  <em>F-type</em> (coax), <em>BNC</em> (coax for video/legacy 10base2).</li>
  <li><strong>Transceivers</strong> &mdash; <em>SFP</em> (1 G), <em>SFP+</em> (10 G),
  <em>SFP28</em> (25 G), <em>QSFP+</em> (40 G), <em>QSFP28</em> (100 G).</li>
</ul>

<h3>Power over Ethernet (PoE)</h3>
<table class="tbl">
  <thead><tr><th>Standard</th><th>Name</th><th>Power at PD</th><th>Pairs</th></tr></thead>
  <tbody>
    <tr><td>802.3af</td><td>PoE</td><td>12.95 W (15.4 W at PSE)</td><td>2 pairs</td></tr>
    <tr><td>802.3at</td><td>PoE+</td><td>25.5 W (30 W at PSE)</td><td>2 pairs</td></tr>
    <tr><td>802.3bt Type 3</td><td>PoE++</td><td>51 W (60 W at PSE)</td><td>4 pairs</td></tr>
    <tr><td>802.3bt Type 4</td><td>PoE++</td><td>71.3 W (~90-100 W at PSE)</td><td>4 pairs</td></tr>
  </tbody>
</table>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p>Cat 6 reaches 10 G only out to 55 m, not the full 100 m. For 10 G at 100 m, spec
  <strong>Cat 6a</strong>. Cat 7 isn't a TIA-recognized standard in North America.</p>
</div>
"""

S5_BODY = """
<p>Topology is a question of <em>shape</em>. The exam tests both the classic shapes
(star/mesh/bus/ring) and the modern data-center vs campus architectures (spine-leaf vs
three-tier). The vocabulary matters more than the geometry.</p>

<h3>Classic physical topologies</h3>
<ul>
  <li><strong>Star / hub-and-spoke</strong> &mdash; every endpoint terminates on a central
  device. Today's default Ethernet layout.</li>
  <li><strong>Mesh</strong> &mdash; every node connects to every other. <em>Full mesh</em> is
  highly redundant but cost grows as <code>n(n-1)/2</code>; <em>partial mesh</em> is the common
  WAN-core compromise.</li>
  <li><strong>Bus</strong> &mdash; single shared backbone with terminators. Historical
  10base2/5; one break kills everything.</li>
  <li><strong>Ring</strong> &mdash; each node connects to two neighbors. Token Ring, FDDI;
  dual-ring offers fault tolerance.</li>
  <li><strong>Point-to-point</strong> &mdash; dedicated link between exactly two endpoints
  (WAN circuits, microwave links).</li>
  <li><strong>Hybrid</strong> &mdash; any mix; most real networks.</li>
</ul>

<h3>Campus three-tier</h3>
<ul>
  <li><strong>Access</strong> &mdash; user-facing switches with PoE, port security, VLAN
  assignment.</li>
  <li><strong>Distribution</strong> &mdash; aggregation switches, ACLs, inter-VLAN routing,
  redundancy boundary.</li>
  <li><strong>Core</strong> &mdash; high-speed backbone; no policy, just forward fast.</li>
</ul>
<p><strong>Collapsed core</strong> merges core + distribution &mdash; common for smaller
campuses.</p>

<h3>Data center: spine-leaf</h3>
<p>A two-tier <em>Clos</em> fabric. Every <strong>leaf</strong> (top-of-rack) connects to every
<strong>spine</strong>, with no leaf-to-leaf or spine-to-spine links.</p>

<figure class="diagram">
  <div class="mermaid">
flowchart TB
  S1[Spine 1] --- L1[Leaf 1]
  S1 --- L2[Leaf 2]
  S1 --- L3[Leaf 3]
  S2[Spine 2] --- L1
  S2 --- L2
  S2 --- L3
  S3[Spine 3] --- L1
  S3 --- L2
  S3 --- L3
  </div>
  <figcaption>Every leaf is exactly one hop from every other leaf via any spine.</figcaption>
</figure>

<ul>
  <li><strong>ECMP</strong> &mdash; equal-cost multipath; every flow is one hop leaf-to-leaf.</li>
  <li>Predictable, low latency &mdash; perfect for east-west traffic between VMs/containers.</li>
  <li>No spanning-tree blocking &mdash; fabric is fully active via L3 + VXLAN overlays.</li>
  <li>Scale horizontally by adding spines (more bandwidth) or leaves (more ports).</li>
</ul>

<h3>North-south vs east-west</h3>
<ul>
  <li><strong>North-south</strong> &mdash; traffic <em>into and out of</em> the data center
  (client &harr; server). Perimeter policy applies.</li>
  <li><strong>East-west</strong> &mdash; server-to-server traffic <em>within</em> the data
  center (microservices, replication, vMotion). Now the dominant pattern &mdash; which is why
  spine-leaf exists.</li>
</ul>

<h3>Physical plant</h3>
<ul>
  <li><strong>MDF (Main Distribution Frame)</strong> &mdash; the building's main wiring center:
  ISP demarc, core routers, primary switches.</li>
  <li><strong>IDF (Intermediate Distribution Frame)</strong> &mdash; wiring closet on each
  floor/zone, fed from the MDF; access switches live here.</li>
  <li><strong>Demarc / demarc extension</strong> &mdash; the legal handoff between the ISP and
  the customer.</li>
</ul>

<div class="callout bz">
  <div class="c-label">Deeper dive</div>
  <p>Logical and physical topologies don't have to match. Token Ring was a physical star (all
  hosts plugged into a MAU) but a logical ring (token passing around in a loop). When the exam
  says &ldquo;topology&rdquo; assume physical unless it specifies otherwise.</p>
</div>
"""

S6_BODY = """
<p>IPv4 subnetting is the heaviest math on the Network+ exam. The good news: a small set of
patterns covers almost every question, and once you can do them on autopilot you'll bank
points consistently.</p>

""" + VISUAL_AID.format(n=3, h=1180, title="IPv4 Addressing & Subnetting -- bit grid") + """

<h3>Address basics</h3>
<ul>
  <li>32 bits, four dotted octets (each 0-255).</li>
  <li><strong>Network bits</strong> identify the subnet; <strong>host bits</strong> identify
  devices on it.</li>
  <li>Two addresses per subnet are reserved: the <em>network</em> (all host bits 0) and the
  <em>broadcast</em> (all host bits 1).</li>
  <li><strong>Usable hosts</strong> = 2<sup>(32-prefix)</sup> &minus; 2.</li>
</ul>

<h3>Classful (legacy) ranges</h3>
<table class="tbl">
  <thead><tr><th>Class</th><th>First octet</th><th>Default mask</th><th>Use</th></tr></thead>
  <tbody>
    <tr><td>A</td><td>1-126</td><td>/8</td><td>very large nets</td></tr>
    <tr><td>B</td><td>128-191</td><td>/16</td><td>medium</td></tr>
    <tr><td>C</td><td>192-223</td><td>/24</td><td>small</td></tr>
    <tr><td>D</td><td>224-239</td><td>&mdash;</td><td>multicast</td></tr>
    <tr><td>E</td><td>240-255</td><td>&mdash;</td><td>experimental</td></tr>
  </tbody>
</table>
<p>Today everything is <strong>classless (CIDR)</strong> &mdash; a prefix length defines the
boundary.</p>

<h3>Special blocks</h3>
<ul>
  <li><strong>Private (RFC 1918)</strong> &mdash; <code>10.0.0.0/8</code>,
  <code>172.16.0.0/12</code>, <code>192.168.0.0/16</code>.</li>
  <li><strong>Loopback</strong> &mdash; <code>127.0.0.0/8</code> (typically
  <code>127.0.0.1</code>).</li>
  <li><strong>APIPA / link-local</strong> &mdash; <code>169.254.0.0/16</code>. A host
  self-assigns one of these when DHCP fails.</li>
  <li><strong>Documentation</strong> &mdash; 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24.</li>
  <li><strong>Multicast</strong> &mdash; 224.0.0.0/4.</li>
  <li><strong>Carrier-grade NAT</strong> &mdash; 100.64.0.0/10.</li>
</ul>

<h3>CIDR / subnetting cheat sheet</h3>
<table class="tbl">
  <thead><tr><th>Prefix</th><th>Mask</th><th>Block size (last octet)</th><th>Usable hosts</th></tr></thead>
  <tbody>
    <tr><td>/24</td><td>255.255.255.0</td><td>256</td><td>254</td></tr>
    <tr><td>/25</td><td>255.255.255.128</td><td>128</td><td>126</td></tr>
    <tr><td>/26</td><td>255.255.255.192</td><td>64</td><td>62</td></tr>
    <tr><td>/27</td><td>255.255.255.224</td><td>32</td><td>30</td></tr>
    <tr><td>/28</td><td>255.255.255.240</td><td>16</td><td>14</td></tr>
    <tr><td>/29</td><td>255.255.255.248</td><td>8</td><td>6</td></tr>
    <tr><td>/30</td><td>255.255.255.252</td><td>4</td><td>2</td></tr>
    <tr><td>/31</td><td>255.255.255.254</td><td>2</td><td>2 (RFC 3021, point-to-point)</td></tr>
  </tbody>
</table>

<h3>Worked example</h3>
<p>Given <code>192.168.10.85/27</code>:</p>
<ol>
  <li>/27 means a block size of <strong>32</strong> in the last octet.</li>
  <li>Subnets step by 32: 0, 32, 64, 96, 128, &hellip;</li>
  <li>85 falls inside 64-95, so the subnet is <code>192.168.10.64/27</code>.</li>
  <li>Network <code>.64</code>, first host <code>.65</code>, last host <code>.94</code>,
  broadcast <code>.95</code>.</li>
  <li>Usable hosts: 2<sup>5</sup> &minus; 2 = <strong>30</strong>.</li>
</ol>

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>Every subnetting question reduces to: <em>find the block size, walk by it, locate the
  block your address falls in, then read off network/first/last/broadcast.</em></p>
</div>

<h3>VLSM (Variable-Length Subnet Masking)</h3>
<p>Mix different prefix lengths inside the same parent block so subnets fit actual need.
Always allocate <em>largest subnets first</em>, then carve smaller ones from the remaining
space. Saves address space and keeps routing summarization clean.</p>

<h3>Inspecting an interface</h3>
<div class="term">
  <div class="term-bar">
    <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
    <span class="lbl">linux</span><button class="copy">copy</button>
  </div>
<pre>ip <span class="flag">-br</span> addr show</pre>
</div>
<div class="breakdown">
  <div class="bd-title">Command Breakdown</div>
  <dl>
    <dt>ip</dt><dd>The modern Linux net-tools replacement (iproute2).</dd>
    <dt>-br</dt><dd>Brief format &mdash; one line per interface.</dd>
    <dt>addr show</dt><dd>Print L3 address state. <code>route show</code> for the routing table.</dd>
  </dl>
</div>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p>Network and broadcast addresses are <strong>not</strong> assignable to hosts (except in a
  /31 or /32). Routers select routes by <em>longest-prefix match</em>, not administrative
  distance. A host with a 169.254.x.x address could not reach DHCP &mdash; investigate at
  L1/L2 first.</p>
</div>
"""

S7_BODY = """
<p>IPv6 isn't optional anymore &mdash; the exam expects you to recognize address types,
understand NDP, and know why <em>blanket-blocking</em> ICMPv6 breaks everything.</p>

<h3>Format and shortening</h3>
<ul>
  <li>128 bits, written as eight groups of four hex digits, colon-separated.</li>
  <li>Leading zeros in a group can be dropped; one run of all-zero groups can be replaced by
  <code>::</code> (only once per address).</li>
  <li>Example: <code>2001:0db8:0000:0000:0000:ff00:0042:8329</code> &rarr;
  <code>2001:db8::ff00:42:8329</code>.</li>
  <li>Standard LAN prefix is <strong>/64</strong>: 64 bits of subnet, 64 bits of interface ID.</li>
</ul>

<h3>Address types (RFC 4291)</h3>
<table class="tbl">
  <thead><tr><th>Prefix</th><th>Type</th><th>Use</th></tr></thead>
  <tbody>
    <tr><td><code>2000::/3</code></td><td>Global Unicast (GUA)</td><td>routable on the public Internet</td></tr>
    <tr><td><code>fc00::/7</code> (practically <code>fd00::/8</code>)</td><td>Unique Local (ULA)</td><td>private/internal, not Internet-routable</td></tr>
    <tr><td><code>fe80::/10</code></td><td>Link-Local</td><td>auto-configured, scoped to one link; required on every interface</td></tr>
    <tr><td><code>ff00::/8</code></td><td>Multicast</td><td>replaces broadcast entirely</td></tr>
    <tr><td><code>::1/128</code></td><td>Loopback</td><td>equivalent to 127.0.0.1</td></tr>
    <tr><td><code>::/128</code></td><td>Unspecified</td><td>&ldquo;no address yet&rdquo; (DAD source)</td></tr>
  </tbody>
</table>
<p>There is <strong>no broadcast</strong> in IPv6 &mdash; well-known multicast groups do that
work (e.g., <code>ff02::1</code> all-nodes, <code>ff02::2</code> all-routers).</p>

<h3>Auto-configuration</h3>
<ul>
  <li><strong>SLAAC (Stateless Address Autoconfiguration)</strong> &mdash; the host learns the
  prefix from a Router Advertisement and forms its own address. Interface ID can be
  <em>EUI-64</em>-derived or <em>privacy/randomized</em> (the modern default).</li>
  <li><strong>DHCPv6</strong> &mdash; stateful (assigns the full address) or stateless (only
  DNS and options; prefix still via SLAAC). The RA's <em>M</em> and <em>O</em> flags decide
  which.</li>
</ul>

<h3>EUI-64 (derive from MAC)</h3>
<ol>
  <li>Split the 48-bit MAC in half.</li>
  <li>Insert <code>FFFE</code> in the middle.</li>
  <li>Flip the 7th bit (the U/L bit) of the first octet.</li>
</ol>
<p>Example: MAC <code>00:1A:2B:3C:4D:5E</code> &rarr; interface ID
<code>021A:2BFF:FE3C:4D5E</code>.</p>

<h3>NDP (Neighbor Discovery Protocol) &mdash; ICMPv6</h3>
<table class="tbl">
  <thead><tr><th>Type</th><th>Message</th><th>Replaces</th></tr></thead>
  <tbody>
    <tr><td>133</td><td>Router Solicitation (RS)</td><td>&mdash;</td></tr>
    <tr><td>134</td><td>Router Advertisement (RA)</td><td>announces prefix/gateway</td></tr>
    <tr><td>135</td><td>Neighbor Solicitation (NS)</td><td>ARP request</td></tr>
    <tr><td>136</td><td>Neighbor Advertisement (NA)</td><td>ARP reply</td></tr>
    <tr><td>137</td><td>Redirect</td><td>ICMP redirect</td></tr>
  </tbody>
</table>
<p><strong>DAD</strong> (Duplicate Address Detection) uses an NS to confirm the chosen address
is unique before claiming it.</p>

<h3>IPv4 &harr; IPv6 transition</h3>
<ul>
  <li><strong>Dual stack</strong> &mdash; host runs both protocols at once (preferred path
  forward).</li>
  <li><strong>Tunneling</strong> &mdash; 6in4, GRE, Teredo, ISATAP carry IPv6 across IPv4.</li>
  <li><strong>Translation</strong> &mdash; NAT64/DNS64 lets v6-only clients reach v4 services.</li>
</ul>

<div class="callout warn">
  <div class="c-label">Don't</div>
  <p>Don't blanket-block ICMPv6. NDP types 133-137 are required for IPv6 to function &mdash;
  filter them and link-local discovery breaks. Block ICMPv6 surgically (e.g., rate-limit echo)
  or not at all.</p>
</div>
"""

S8_BODY = """
<p>Cloud is on the exam because the network team owns the connection to it. The skill being
tested isn't &ldquo;how do I program AWS?&rdquo; &mdash; it's &ldquo;where is the
shared-responsibility line, and how does the network overlay on top of the underlying physical
fabric?&rdquo;</p>

<h3>Service models &mdash; who manages what</h3>
<table class="tbl">
  <thead><tr><th>Model</th><th>Customer manages</th><th>Provider manages</th><th>Examples</th></tr></thead>
  <tbody>
    <tr><td>IaaS</td><td>OS, runtime, app, data</td><td>virtualization, storage, network, physical</td><td>EC2, Azure VMs</td></tr>
    <tr><td>PaaS</td><td>app, data</td><td>OS + everything below</td><td>App Engine, Elastic Beanstalk, Heroku</td></tr>
    <tr><td>SaaS</td><td>config + data</td><td>everything else</td><td>M365, Salesforce, Gmail</td></tr>
  </tbody>
</table>

<h3>Deployment models</h3>
<ul>
  <li><strong>Public</strong> &mdash; multi-tenant provider cloud.</li>
  <li><strong>Private</strong> &mdash; single-tenant, on-prem or hosted.</li>
  <li><strong>Hybrid</strong> &mdash; mix, with workloads moving between on-prem and cloud.</li>
  <li><strong>Community</strong> &mdash; shared by orgs with common needs (e.g., GovCloud).</li>
</ul>

<h3>Cloud networking primitives</h3>
<ul>
  <li><strong>VPC / VNet</strong> &mdash; your isolated virtual network in the provider.</li>
  <li><strong>Subnets</strong> &mdash; public (route to Internet Gateway) vs private (route via NAT GW).</li>
  <li><strong>Security Group</strong> &mdash; <em>stateful</em>, instance-level allow-list firewall.</li>
  <li><strong>NACL</strong> &mdash; <em>stateless</em> subnet-level ACL; needs explicit allow rules in both directions.</li>
  <li><strong>Direct Connect / ExpressRoute</strong> &mdash; private circuit between corporate site and cloud (skips the Internet).</li>
  <li><strong>Transit Gateway / Hub-and-spoke VPCs</strong> &mdash; central transit between many VPCs and on-prem.</li>
</ul>

<h3>Software-Defined Networking (SDN)</h3>
<p>SDN separates the <strong>control plane</strong> (decides where traffic goes) from the
<strong>data plane</strong> (forwards the packets). A centralized controller programs
forwarding rules into many devices via APIs (e.g., OpenFlow). The N10-009 splits the planes
into:</p>
<ul>
  <li><strong>Application plane</strong> &mdash; northbound apps consuming controller APIs.</li>
  <li><strong>Control plane</strong> &mdash; the SDN controller.</li>
  <li><strong>Data / Infrastructure plane</strong> &mdash; switches/routers doing the forwarding.</li>
  <li><strong>Management plane</strong> &mdash; admin/CLI/API access for config and monitoring.</li>
</ul>

<h3>SD-WAN</h3>
<p>Extends SDN ideas to the WAN. Edge appliances at each site use multiple transports (MPLS,
broadband, LTE, 5G) and a central orchestrator chooses paths per-application based on policy
(latency / loss / cost).</p>
<ul>
  <li><strong>Transport-agnostic</strong> &mdash; any underlay works; tunnels (often IPsec) form the overlay.</li>
  <li><strong>Application-aware</strong> &mdash; voice over LTE, bulk backup over broadband, etc.</li>
  <li><strong>Zero-touch provisioning</strong> &mdash; edge boxes auto-onboard via the orchestrator.</li>
</ul>

<h3>Overlay tech: VXLAN</h3>
<ul>
  <li>Encapsulates L2 Ethernet frames in UDP packets so VLAN-style segments can ride across an L3 fabric.</li>
  <li>Uses a 24-bit <strong>VNI</strong> &rarr; ~16 million segments (vs ~4094 with 802.1Q).</li>
  <li>Underpins spine-leaf data-center designs and VM/container fabrics.</li>
</ul>

<h3>Zero Trust, SASE, SSE</h3>
<ul>
  <li><strong>Zero Trust</strong> &mdash; <em>never trust, always verify.</em> Identity-aware
  policy at every request; no implicit trust based on network location. Pillars: identity,
  device, network, app, data; continuous verification; least privilege.</li>
  <li><strong>SASE</strong> (Secure Access Service Edge) &mdash; convergence of SD-WAN +
  cloud-delivered security (SWG, CASB, FWaaS, ZTNA).</li>
  <li><strong>SSE</strong> (Security Service Edge) &mdash; the security half of SASE (SWG +
  CASB + ZTNA + FWaaS), without the SD-WAN piece.</li>
  <li><strong>ZTNA</strong> &mdash; replaces traditional VPN with per-app brokered access tied
  to user/device identity.</li>
</ul>

<h3>Infrastructure as Code (IaC)</h3>
<p>Provision and manage infrastructure with declarative templates (Terraform, CloudFormation,
ARM/Bicep) or imperative scripts. Benefits: version-controlled, repeatable, peer-reviewable,
drift-detectable.</p>

<h3>Cloud characteristics to know</h3>
<ul>
  <li><strong>Elasticity</strong> &mdash; auto-scale up/down with demand.</li>
  <li><strong>Scalability</strong> &mdash; capacity to grow (vertical vs horizontal).</li>
  <li><strong>Multitenancy</strong> &mdash; multiple customers share physical resources, isolated logically.</li>
  <li><strong>Pay-as-you-go / OpEx</strong> &mdash; usage-based billing model.</li>
</ul>

<div class="callout do">
  <div class="c-label">Do this</div>
  <p>When you hear &ldquo;shared responsibility&rdquo;: the cloud provider is responsible for
  the security <em>of</em> the cloud; the customer is responsible for security <em>in</em> the
  cloud (data, IAM, network rules).</p>
</div>
"""

S9_BODY = """
<p>Routing decides how a packet leaves a router. Two big questions answer almost every
routing item on the exam: <em>which source of a route gets installed</em>, and <em>how do
the dynamic protocols differ</em>.</p>

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>The router doesn't pick the "best" route by feel &mdash; it follows a deterministic
  ladder. Longest-prefix match first, then administrative distance, then the protocol's own
  metric. Internalize that order and most routing questions answer themselves.</p>
</div>

<h3>Static vs dynamic</h3>
<ul>
  <li><strong>Static routes</strong> &mdash; manually configured next-hop entries. Simple,
  predictable, no CPU cost, but don't react to topology changes.</li>
  <li><strong>Default route</strong> &mdash; the static <code>0.0.0.0/0</code> "gateway of
  last resort." Common on stubs/spokes.</li>
  <li><strong>Floating static</strong> &mdash; a static route with a deliberately high AD so
  it only installs if the dynamic route disappears. Backup path.</li>
  <li><strong>Dynamic routes</strong> &mdash; learned via RIP, OSPF, EIGRP, BGP. Adapt to
  failures automatically but consume CPU and bandwidth for adjacencies/updates.</li>
</ul>

<h3>Administrative distance (AD) &mdash; the source ranking</h3>
<table class="tbl">
  <thead><tr><th>Source</th><th>AD</th></tr></thead>
  <tbody>
    <tr><td>Directly connected</td><td>0</td></tr>
    <tr><td>Static route</td><td>1</td></tr>
    <tr><td>eBGP</td><td>20</td></tr>
    <tr><td>EIGRP (internal)</td><td>90</td></tr>
    <tr><td>OSPF</td><td>110</td></tr>
    <tr><td>IS-IS</td><td>115</td></tr>
    <tr><td>RIP</td><td>120</td></tr>
    <tr><td>EIGRP (external)</td><td>170</td></tr>
    <tr><td>iBGP</td><td>200</td></tr>
    <tr><td>Unreachable</td><td>255</td></tr>
  </tbody>
</table>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p><strong>Longest-prefix match beats AD.</strong> If RIP learns 10.1.2.0/24 and OSPF learns
  10.0.0.0/8, a packet to 10.1.2.55 takes the RIP route &mdash; AD never enters the picture
  because the prefixes differ.</p>
</div>

<h3>RIP / OSPF / EIGRP / BGP at a glance</h3>
<table class="tbl">
  <thead><tr><th>Protocol</th><th>Type</th><th>Metric</th><th>Scope</th><th>Note</th></tr></thead>
  <tbody>
    <tr><td>RIP / RIPv2</td><td>Distance vector</td><td>Hop count (max 15)</td><td>IGP, small nets</td><td>Slow, 30 s updates, broadcast/multicast</td></tr>
    <tr><td>OSPF</td><td>Link-state</td><td>Cost (10&sup8;/BW)</td><td>IGP, area hierarchy</td><td>Open, areas + ABRs</td></tr>
    <tr><td>EIGRP</td><td>Advanced distance vector</td><td>Composite (BW/delay)</td><td>IGP</td><td>Cisco origin, now open; DUAL algorithm</td></tr>
    <tr><td>BGP</td><td>Path vector</td><td>AS-path + attributes</td><td>EGP (Internet)</td><td>eBGP between ASes, iBGP within</td></tr>
  </tbody>
</table>

<h3>NAT and PAT</h3>
<ul>
  <li><strong>Static NAT</strong> &mdash; permanent one-to-one mapping (e.g., a public IP to a
  web server's private IP).</li>
  <li><strong>Dynamic NAT</strong> &mdash; many-to-many from a pool of public addresses.</li>
  <li><strong>PAT / NAT overload</strong> &mdash; many private hosts share a single public IP,
  distinguished by source port. The dominant flavor at the home/SMB edge.</li>
</ul>

<h3>First-Hop Redundancy (FHRP)</h3>
<ul>
  <li><strong>HSRP</strong> &mdash; Cisco. Active/standby; virtual IP + virtual MAC on a group.</li>
  <li><strong>VRRP</strong> &mdash; open IEEE/IETF standard equivalent of HSRP.</li>
  <li><strong>GLBP</strong> &mdash; Cisco. Active/active load balancing across multiple gateways.</li>
</ul>

<div class="callout do">
  <div class="c-label">Do this</div>
  <p>When you see "two routers, one virtual IP, end hosts don't notice failover," answer FHRP
  (HSRP/VRRP/GLBP). When you see "two switches, four links bundled," answer LACP. When you
  see "loop-free L2," answer STP/RSTP. Those three patterns clear a lot of D2 questions fast.</p>
</div>
"""

S10_BODY = """
<p>Switching is everything that happens at L2 before a router has to get involved. The exam
hammers four areas: VLANs and trunks, Spanning Tree, link aggregation, and port security.</p>

<h3>VLANs and 802.1Q trunks</h3>
<ul>
  <li>A <strong>VLAN</strong> is a logical broadcast domain on a switch. Two ports in
  different VLANs can't reach each other at L2 even if they're on the same switch.</li>
  <li><strong>Access ports</strong> belong to one VLAN; frames are untagged.</li>
  <li><strong>Trunk ports</strong> carry many VLANs by inserting a <strong>4-byte 802.1Q
  tag</strong> (12-bit VLAN ID = up to 4094 usable IDs) between the source MAC and the
  EtherType.</li>
  <li>The <strong>native VLAN</strong> on a trunk is <em>untagged</em>. It must match on both
  ends, and best practice is to set it to an unused VLAN so VLAN-hopping attacks can't piggy-
  back on VLAN 1.</li>
  <li><strong>Voice VLAN</strong> &mdash; lets an IP phone tag its own traffic while the PC
  behind it uses the access VLAN.</li>
  <li><strong>Inter-VLAN routing</strong> &mdash; needs a router or L3 switch; "router on a
  stick" puts subinterfaces per VLAN on a single trunked link.</li>
</ul>

<h3>Spanning Tree (STP / RSTP / MSTP)</h3>
<table class="tbl">
  <thead><tr><th>Standard</th><th>Name</th><th>Note</th></tr></thead>
  <tbody>
    <tr><td>802.1D</td><td>STP</td><td>Classic; ~30-50 s convergence</td></tr>
    <tr><td>802.1w</td><td>RSTP (Rapid)</td><td>Sub-second convergence; today's default</td></tr>
    <tr><td>802.1s</td><td>MSTP</td><td>Multiple instances, one per group of VLANs</td></tr>
  </tbody>
</table>
<ul>
  <li><strong>Root bridge</strong> = switch with the lowest Bridge ID (priority + MAC). Lower
  priority wins; ties break on MAC.</li>
  <li><strong>Port states (802.1D)</strong>: Blocking &rarr; Listening &rarr; Learning &rarr; Forwarding (plus Disabled).</li>
  <li><strong>Port roles (RSTP)</strong>: Root, Designated, Alternate, Backup.</li>
  <li><strong>PortFast</strong> skips the Listening/Learning wait on access ports; pair with
  <strong>BPDU Guard</strong> so a misconfigured switch on an access port doesn't take over.</li>
</ul>

<h3>Link aggregation (LACP)</h3>
<ul>
  <li><strong>LACP</strong> = IEEE 802.3ad, the open standard for bundling multiple links into
  one logical interface (EtherChannel / port-channel). Modes: <code>active</code> /
  <code>passive</code> / static-on.</li>
  <li><strong>PAgP</strong> is the Cisco-proprietary predecessor. Modes: <code>auto</code> / <code>desirable</code>.</li>
  <li>All members must match in speed, duplex, MTU, and VLAN config or the bundle err-disables.</li>
</ul>

<h3>Port security and ARP-layer hardening</h3>
<ul>
  <li><strong>Port security</strong> &mdash; limit MAC addresses per port. Modes: <code>protect</code>
  (silent drop), <code>restrict</code> (drop + log), <code>shutdown</code> (default; port goes
  err-disabled).</li>
  <li><strong>Sticky MAC</strong> &mdash; dynamically learned MACs are saved to running config
  as if statically configured.</li>
  <li><strong>DHCP snooping</strong> &mdash; blocks rogue DHCP servers and builds a binding
  table of <em>legitimate</em> MAC/IP/port mappings.</li>
  <li><strong>Dynamic ARP Inspection (DAI)</strong> &mdash; uses the snooping binding table to
  drop ARP replies that don't match. Defeats ARP poisoning / on-path attacks.</li>
</ul>

<h3>Power over Ethernet (recap)</h3>
<p>PoE is delivered by the access switch (Power Sourcing Equipment / PSE) to powered devices
(PDs) such as APs and phones. Standards: <strong>802.3af</strong> (15.4 W), <strong>802.3at /
PoE+</strong> (30 W), <strong>802.3bt Type 3/4</strong> (60/90+ W). See Section 04 for the
full table.</p>

<div class="callout caution">
  <div class="c-label">Gotcha</div>
  <p>DHCP snooping defeats <em>rogue DHCP</em>. <strong>DAI</strong> defeats <em>ARP
  poisoning</em>. They work together &mdash; the binding table that snooping builds is what
  DAI checks against &mdash; but they solve different attacks.</p>
</div>
"""

S11_BODY = """
<p>Wireless on the Network+ is about three lists: the 802.11 amendment ladder, the bands
and non-overlapping channels, and WPA security generations.</p>

<h3>802.11 amendments at a glance</h3>
<table class="tbl">
  <thead><tr><th>Amendment</th><th>Marketing</th><th>Band(s)</th><th>Max PHY rate</th><th>Key feature</th></tr></thead>
  <tbody>
    <tr><td>802.11a</td><td>&mdash;</td><td>5 GHz</td><td>54 Mbps</td><td>OFDM</td></tr>
    <tr><td>802.11b</td><td>&mdash;</td><td>2.4 GHz</td><td>11 Mbps</td><td>DSSS</td></tr>
    <tr><td>802.11g</td><td>&mdash;</td><td>2.4 GHz</td><td>54 Mbps</td><td>OFDM in 2.4</td></tr>
    <tr><td>802.11n</td><td>Wi-Fi 4</td><td>2.4 / 5 GHz</td><td>~600 Mbps</td><td>MIMO, channel bonding</td></tr>
    <tr><td>802.11ac</td><td>Wi-Fi 5</td><td>5 GHz</td><td>~6.9 Gbps</td><td>256-QAM, MU-MIMO (DL)</td></tr>
    <tr><td>802.11ax</td><td>Wi-Fi 6 / 6E</td><td>2.4 / 5 / <strong>6</strong> GHz</td><td>~9.6 Gbps</td><td>OFDMA, 1024-QAM, TWT</td></tr>
    <tr><td>802.11be</td><td>Wi-Fi 7</td><td>2.4 / 5 / 6 GHz</td><td>~46 Gbps</td><td>320 MHz channels, 4096-QAM, MLO</td></tr>
  </tbody>
</table>

<div class="callout caution">
  <div class="c-label">Reality check</div>
  <p>Those PHY rates are theoretical maxes summed across all spatial streams and channel
  widths. Real-world throughput is a fraction. The exam still expects the headline numbers.</p>
</div>

<h3>Bands and channels</h3>
<ul>
  <li><strong>2.4 GHz</strong> &mdash; longer range, more interference (microwaves, Bluetooth,
  baby monitors). Non-overlapping channels: <strong>1, 6, 11</strong>.</li>
  <li><strong>5 GHz</strong> &mdash; shorter range, more channels (~25 in NA), faster speeds.
  Many channels are DFS (must avoid radar).</li>
  <li><strong>6 GHz</strong> &mdash; Wi-Fi 6E/7. Cleanest spectrum, widest channels (up to 320
  MHz with Wi-Fi 7).</li>
</ul>

<h3>Wireless security</h3>
<table class="tbl">
  <thead><tr><th>Standard</th><th>Cipher / Auth</th><th>Status</th></tr></thead>
  <tbody>
    <tr><td>WEP</td><td>RC4</td><td>Broken &mdash; do not use</td></tr>
    <tr><td>WPA</td><td>TKIP/RC4</td><td>Deprecated</td></tr>
    <tr><td>WPA2-Personal</td><td>AES-CCMP + PSK 4-way handshake</td><td>Widely deployed</td></tr>
    <tr><td>WPA2-Enterprise</td><td>AES-CCMP + 802.1X (RADIUS)</td><td>Enterprise standard</td></tr>
    <tr><td>WPA3-Personal</td><td>AES-CCMP + <strong>SAE</strong></td><td>Resistant to offline cracking</td></tr>
    <tr><td>WPA3-Enterprise</td><td>AES-GCMP + 802.1X (with optional 192-bit mode)</td><td>High-security mode</td></tr>
  </tbody>
</table>

<div class="callout why">
  <div class="c-label">Why it matters</div>
  <p>WPA3's headline change isn't &ldquo;new AES&rdquo; &mdash; AES was already in WPA2. The
  change is <strong>SAE</strong> (Simultaneous Authentication of Equals / Dragonfly), which
  replaces the WPA2 4-way handshake. SAE makes captured handshakes useless for offline
  dictionary attacks.</p>
</div>

<h3>Antennas and deployment</h3>
<ul>
  <li><strong>Omnidirectional</strong> &mdash; radiates 360 degrees. Default for indoor APs.</li>
  <li><strong>Yagi / patch / parabolic</strong> &mdash; directional. Pick for point-to-point
  building bridges or to shape an indoor coverage edge.</li>
  <li><strong>BSS / ESS</strong> &mdash; a BSS is one AP's cell; an ESS is multiple APs sharing
  one SSID so clients can roam.</li>
  <li><strong>Site survey</strong> &mdash; passive and active surveys measure RSSI, SNR, and
  channel utilization to plan AP placement.</li>
</ul>

<div class="callout warn">
  <div class="c-label">Don't</div>
  <p>Don't deploy WEP, plain WPA (TKIP), or run an open SSID for anything other than a guest
  captive portal. Adjacent-channel interference is worse than co-channel because CSMA/CA can't
  coordinate &mdash; stick to 1/6/11 on 2.4 GHz.</p>
</div>
"""

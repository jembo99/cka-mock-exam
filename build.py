#!/usr/bin/env python3
"""Build the cka-mock-exam repo from the CKA-PREP-2025-v2 repo with new names and values."""
import os, shutil, re, sys

SRC = os.environ.get("CKA_SRC", os.path.expanduser("~/.cka-prep-src"))
DST = os.path.dirname(os.path.abspath(__file__))
GH_USER = "jembo99"

# old folder -> new folder name
FOLDERS = {
    1: ("Question-1-MariaDB-Persistent-volume", "Question-1-Persistent-Volume"),
    2: ("Question-2-ArgoCD", "Question-2-Helm"),
    3: ("Question-3-Sidecar", "Question-3-Sidecar"),
    4: ("Question-4-Resource-Allocation", "Question-4-Resource-Allocation"),
    5: ("Question-5-HPA", "Question-5-HPA"),
    6: ("Question-6-CRDs", "Question-6-CRDs"),
    7: ("Question-7-PriorityClass", "Question-7-PriorityClass"),
    8: ("Question-8-CNI-Network-Policy", "Question-8-CNI"),
    9: ("Question-9-Cri-Dockerd", "Question-9-Container-Runtime"),
    10: ("Question-10-Taints-Tolerations", "Question-10-Taints-Tolerations"),
    11: ("Question-11-Gateway-API", "Question-11-Gateway-API"),
    12: ("Question-12-Ingress", "Question-12-Ingress"),
    13: ("Question-13-Network-Policy", "Question-13-Network-Policy"),
    14: ("Question-14-Storage-Class", "Question-14-Storage-Class"),
    15: ("Question-15-Etcd-Fix", "Question-15-Control-Plane"),
    16: ("Question-16-NodePort", "Question-16-NodePort"),
    17: ("Question-17-TLS-Config", "Question-17-TLS-Config"),
    18: ("Question-18-Kubectl-Patch", "Question-18-Kubectl-Patch"),
    19: ("Question-19-Resource-Allocation-v2", "Question-19-Resource-Allocation-v2"),
}

# Ordered replacements applied to LabSetUp.bash, validate.bash and cleanup.bash.
# A dict value can also be {"file": [...]} for file-specific lists.
R = {}
R[1] = [("mariadb:10.6", "__IMG__"), ("MariaDB", "Inventory DB"), ("mariadb-pv", "inventory-pv"),
        ("mariadb-deploy.yaml", "inventory-deploy.yaml"), ("mariadb-storage", "inventory-storage"),
        ("mariadb", "inventory"), ("__IMG__", "mariadb:10.6"), ("250Mi", "350Mi")]
R[2] = {"validate.bash": [
            ("Namespace 'argocd'", "Namespace 'gitops'"),
            ("kubectl get namespace argocd", "kubectl get namespace gitops"),
            ("Helm repo 'argocd'", "Helm repo 'argo'"),
            ('grep -q "argocd"', 'grep -qE "^argo[[:space:]]"'),
            ("grep argocd | grep", 'grep -E "^argo[[:space:]]" | grep'),
            ("/root/argo-helm.yaml", "/root/argocd-template.yaml"),
            ("Manifest references argocd namespace", "Manifest references gitops namespace"),
            ('grep -q "namespace.*argocd\\|argocd"', 'grep -q "namespace: gitops"')],
        "cleanup.bash": [
            ("helm uninstall argocd -n argocd", "helm uninstall argocd -n gitops"),
            ("kubectl delete namespace argocd", "kubectl delete namespace gitops"),
            ("helm repo remove argocd", "helm repo remove argo"),
            ("/root/argo-helm.yaml ~/argo-helm.yaml", "/root/argocd-template.yaml")]}
R[3] = [("wordpress:php8.2-apache", "__IMG__"), ("wordpress.log", "blog.log"),
        ("WordPress is running...", "Blog is running..."), ("WordPress", "Blog"), ("wordpress", "blog"),
        ("__IMG__", "wordpress:php8.2-apache"), ("sidecar", "log-shipper"),
        ("busybox:stable", "busybox:1.36"), ("default", "media"),
        ("set -e\n", "set -e\nkubectl create ns media --dry-run=client -o yaml | kubectl apply -f -\n")]
R[4] = [("wordpress:6.2-apache", "__IMG__"), ("WordPress", "Shopfront"), ("wordpress", "shopfront"),
        ("__IMG__", "wordpress:6.2-apache"), ("init-setup", "prepare-config"),
        ("replicas: 3", "replicas: 4"), ('== "3"', '== "4"'), ("-ge 3", "-ge 4"),
        ("All 3", "All 4"), ("has 3 replicas", "has 4 replicas"), ("all 3", "all 4")]
R[5] = [("apache-server", "web-scaler"), ("apache-deployment", "checkout-api"),
        ("-n autoscale", "-n scaling"), ("namespace autoscale", "namespace scaling"),
        ("namespace: autoscale", "namespace: scaling"), ("'autoscale'", "'scaling'"),
        ("Namespace: autoscale", "Namespace: scaling"),
        ('[[ "$UTIL" == "50" ]]', '[[ "$UTIL" == "65" ]]'), ("is 50% utilization", "is 65% utilization"),
        ('minReplicas}")" == "1"', 'minReplicas}")" == "2"'), ("minReplicas is 1", "minReplicas is 2"),
        ('maxReplicas}")" == "4"', 'maxReplicas}")" == "6"'), ("maxReplicas is 4", "maxReplicas is 6"),
        ('stabilizationWindowSeconds}")" == "30"', 'stabilizationWindowSeconds}")" == "90"'),
        ("stabilizationWindowSeconds is 30", "stabilizationWindowSeconds is 90")]
R[6] = [("/root/resources.yaml", "/root/cm-crds.txt"), ("/root/subject.yaml", "/root/issuer-ref.txt"),
        ('grep -qi "subject\\|organization\\|country\\|province\\|locality"', 'grep -qi "issuerRef\\|group\\|kind"'),
        ("contains subject specification info", "contains issuerRef specification info")]
R[7] = [("busybox-logger", "audit-logger"), ("high-priority", "elevated-priority"),
        ("user-critical", "team-urgent"), ("value: 1000", "value: 2500"),
        ("-n priority", "-n ops"), ("namespace priority", "namespace ops"),
        ("namespace: priority", "namespace: ops"), ("'priority'", "'ops'"),
        ('echo "Creating deployment:',
         'cat <<EOF | kubectl apply -f -\napiVersion: scheduling.k8s.io/v1\nkind: PriorityClass\nmetadata:\n  name: team-low\nvalue: 800\nglobalDefault: false\ndescription: "Low user-defined priority class"\nEOF\n\necho "Creating deployment:')]
R[8] = [("v3.28.2", "v3.29.1")]
R[9] = [("131072", "262144"), ("/root/cri-dockerd.deb", "/opt/cri-dockerd.deb")]
R[10] = [("PERMISSION", "tier"), ("granted", "gpu")]
R[11] = [("gateway.web.k8s.local", "secure.shop.k8s.local"), ("web-gateway", "shop-gateway"),
         ("web-route", "shop-route"), ("web-tls", "shop-tls"), ("web-service", "shop-service"),
         ("web-deployment", "shop-deployment"), ("nginx-class", "edge-class"), ("app: web", "app: shop"),
         ("ingress web ", "ingress shop "), ("Ingress: web", "Ingress: shop"),
         ("  name: web\n  annotations", "  name: shop\n  annotations"),
         ("      - path: /\n", "      - path: /store\n")]
R[12] = {"*": [("echo-sound", "radio-station"), ("echo-service", "radio-svc"),
               ("ingress echo ", "ingress radio-ingress "), ("Ingress 'echo'", "Ingress 'radio-ingress'"),
               ("deployment echo ", "deployment radio "), ("  name: echo\n", "  name: radio\n"),
               ("app: echo", "app: radio"), ("- name: echo\n", "- name: radio\n")],
         "validate.bash": [("8080", "9090"), ("example.org", "music.example.com"), ("/echo", "/listen")]}
R[13] = [("frontend", "storefront"), ("backend", "warehouse"),
         ("network-policy-1.yaml", "__P1__"), ("network-policy-3.yaml", "network-policy-1.yaml"),
         ("__P1__", "network-policy-3.yaml")]
R[14] = [("local-storage", "fast-ssd"), ("WaitForFirstConsumer", "Immediate")]
R[15] = []
R[16] = {"*": [("nodeport-deployment", "catalog-api"), ("nodeport-service", "catalog-np"),
               ("relative", "payments"), ("30080", "31500")],
         "validate.bash": [("'http'", "'web'"), ('"http"', '"web"')]}
R[17] = [("nginx-static", "secure-site"), ("nginx-config", "site-tls-conf"), ("nginx-tls", "site-tls"),
         ("ckaquestion.k8s.local", "portal.mock.local"), ("nginx-service", "secure-site"),
         ('grep -q "nginx"', 'grep -q "secure-site"')]
R[18] = [("patch-ns", "billing"), ("resource-app", "invoice-api"), ("500m", "750m"),
         ("512Mi", "768Mi"), ("- name: nginx\n", "- name: api\n")]
R[19] = [("relative-fawn", "quiet-otter"), ("wordpress:latest", "__IMG__"), ("WordPress", "Blog"),
         ("wordpress", "blog"), ("__IMG__", "wordpress:latest")]

QUESTIONS = {}
QUESTIONS[1] = """A team deleted the inventory database Deployment by mistake. The Deployment used persistent storage, and the data must be kept by reusing the PersistentVolume that still exists

Task
- A PersistentVolume is retained in the cluster for reuse
- Create a PersistentVolumeClaim named inventory in the namespace inventory
- Access mode: ReadWriteOnce
- Storage: 350Mi
- Update the Deployment manifest at ~/inventory-deploy.yaml so it uses this claim
- Apply the manifest and make sure the Deployment is running and stable"""
QUESTIONS[2] = """Install Argo CD into the cluster with Helm. Its CRDs are already installed and must not be installed again

Task
- Add the official Argo CD Helm repository with the name argo
- Repository URL: https://argoproj.github.io/argo-helm
- Create the namespace gitops
- Generate a Helm template of the argo-cd chart, version 7.7.0, for the namespace gitops
- The generated template must not contain any CRDs
- Save the generated manifest to /root/argocd-template.yaml"""
QUESTIONS[3] = """The Deployment blog in the namespace media writes its log to a file inside the container

Task
- Add a sidecar container named log-shipper to the existing Pod of the Deployment blog
- Image: busybox:1.36
- The sidecar must run the command: /bin/sh -c "tail -f /var/log/blog.log"
- The sidecar must be able to read the log file written by the blog container at /var/log/blog.log
- Do not change the existing container's command"""
QUESTIONS[4] = """You manage the Deployment shopfront in the namespace default. Its Pods must get fair resources

Task
- Scale the Deployment shopfront down to 0 replicas
- Divide the node's available resources evenly across 4 Pods
- Give every Pod the same CPU and memory requests and limits
- Leave enough overhead so the node stays stable
- Init containers and main containers must use exactly the same requests and limits
- Scale the Deployment back to 4 replicas and make sure all Pods are Running"""
QUESTIONS[5] = """Create a HorizontalPodAutoscaler for an existing workload

Task
- Name: web-scaler
- Namespace: scaling
- Target: the Deployment checkout-api in the namespace scaling
- Target CPU utilization per Pod: 65%
- Minimum replicas: 2
- Maximum replicas: 6
- Scale-down stabilization window: 90 seconds"""
QUESTIONS[6] = """cert-manager is installed in the cluster

Task
- Write a list of all cert-manager CRDs to /root/cm-crds.txt
- Using kubectl, extract the documentation of the issuerRef field in the spec of the Certificate custom resource and save it to /root/issuer-ref.txt
- Any output format kubectl supports is accepted"""
QUESTIONS[7] = """The Deployment audit-logger runs in the namespace ops. The cluster already has user-defined PriorityClasses

Task
- Create a PriorityClass named elevated-priority for user workloads
- Its value must be exactly one less than the value of the highest existing user-defined PriorityClass
- Update the Deployment audit-logger in the namespace ops to use elevated-priority
- The Deployment must keep running"""
QUESTIONS[8] = """The cluster has no working CNI. Install one from a manifest

Choose one
- Flannel v0.26.1: https://github.com/flannel-io/flannel/releases/download/v0.26.1/kube-flannel.yml
- Calico v3.29.1: https://raw.githubusercontent.com/projectcalico/calico/v3.29.1/manifests/tigera-operator.yaml

The CNI must
- Let Pods communicate with each other
- Support NetworkPolicy enforcement
- Be installed from a manifest"""
QUESTIONS[9] = """Prepare this node to use cri-dockerd as a container runtime

Task
- Install the Debian package /opt/cri-dockerd.deb with dpkg
- Enable and start the cri-docker service
- Set these kernel parameters, persistent across reboots:
    net.bridge.bridge-nf-call-iptables = 1
    net.ipv6.conf.all.forwarding = 1
    net.ipv4.ip_forward = 1
    net.netfilter.nf_conntrack_max = 262144"""
QUESTIONS[10] = """Task
- Taint the node node01 so that normal Pods are not scheduled on it: key tier, value gpu, effect NoSchedule
- Create a Pod that is scheduled on node01 and Running"""
QUESTIONS[11] = """The application in the namespace default is published with an Ingress named shop over HTTPS. Migrate it to the Gateway API and keep the same HTTPS access and routing

Task
- Create a Gateway named shop-gateway with the hostname secure.shop.k8s.local that keeps the TLS and listener configuration of the Ingress shop
- Create an HTTPRoute named shop-route with the hostname secure.shop.k8s.local that keeps the routing rules of the Ingress shop
- The GatewayClass edge-class is already installed"""
QUESTIONS[12] = """The Deployment radio runs in the namespace radio-station. Its container listens on port 8080

Task
- Expose the Deployment with a Service named radio-svc of type NodePort on Service port 9090
- Create an Ingress named radio-ingress in the namespace radio-station for http://music.example.com/listen
- The Service must answer: curl NODEIP:NODEPORT/listen"""
QUESTIONS[13] = """Two Deployments run in the cluster: storefront in the namespace storefront and warehouse in the namespace warehouse

Task
- Review the NetworkPolicy manifests in ./network-policies
- Deploy the one that allows traffic from storefront to warehouse in the least permissive way
- Do not edit the manifests"""
QUESTIONS[14] = """Task
- Create a StorageClass named fast-ssd with the provisioner rancher.io/local-path and the volume binding mode Immediate
- Do not make it the default when you create it
- Then patch fast-ssd so it becomes the default StorageClass
- fast-ssd must be the only default StorageClass
- Do not modify any existing Deployments or PersistentVolumeClaims"""
QUESTIONS[15] = """After a cluster migration, the control plane is not working: kubectl cannot reach the API server

Task
- Find the cause and fix it, so the kube-apiserver and all control plane components are Running"""
QUESTIONS[16] = """The Deployment catalog-api runs in the namespace payments

Task
- Configure the Deployment's container to expose port 80, named web, protocol TCP
- Create a Service named catalog-np that exposes the container port 80 over TCP
- The Service must be of type NodePort with the node port 31500"""
QUESTIONS[17] = """The Deployment secure-site in the namespace secure-site serves HTTPS. Its nginx configuration is in the ConfigMap site-tls-conf and allows TLSv1.2 and TLSv1.3. The Service secure-site exposes it

Task
- Allow only TLSv1.3
- Add the IP address of the Service secure-site to /etc/hosts with the name portal.mock.local
- These commands must behave as shown:
    curl -vk --tls-max 1.2 https://portal.mock.local   # fails
    curl -vk --tlsv1.3 https://portal.mock.local       # works"""
QUESTIONS[18] = """The Deployment invoice-api in the namespace billing needs higher limits

Task
- Use only kubectl patch (no edit, no apply)
- Set the CPU limit of the container to 750m
- Set the memory limit of the container to 768Mi
- Do not change the requests
- The Deployment must stay available with 2 replicas

Note for this lab: run "history -a" before validating"""
QUESTIONS[19] = """The Deployment blog in the namespace quiet-otter runs 3 replicas

Task
- Edit the Deployment so the resource requests of each Pod divide the node's available resources equally across the 3 replicas
- Limits must not change
- All 3 Pods must be Running"""

def apply(text, reps):
    for old, new in reps:
        text = text.replace(old, new)
    return text

for name in os.listdir(DST):
    if name.startswith("Question-") or name == "scripts":
        shutil.rmtree(os.path.join(DST, name))
shutil.copytree(os.path.join(SRC, "scripts"), os.path.join(DST, "scripts"))
for n, (old, new) in FOLDERS.items():
    s, d = os.path.join(SRC, old), os.path.join(DST, new)
    shutil.copytree(s, d)
    reps = R[n]
    for f in ("LabSetUp.bash", "validate.bash", "cleanup.bash"):
        p = os.path.join(d, f)
        t = open(p).read()
        if isinstance(reps, dict):
            t = apply(t, reps.get("*", []))
            t = apply(t, reps.get(f, []))
        else:
            t = apply(t, reps)
        open(p, "w").write(t)
    q = "# Question %d\n#\n" % n + "\n".join(("# " + line) if line else "#" for line in QUESTIONS[n].split("\n")) + "\n"
    open(os.path.join(d, "Questions.bash"), "w").write(q)
    open(os.path.join(d, "SolutionNotes.bash"), "w").write(
        "# Mock exam mode: no hints here.\n# Solve it like the real exam: kubectl explain, --help and kubernetes.io/docs only.\n")

# scripts: point to the new repo
for f in os.listdir(os.path.join(DST, "scripts")):
    p = os.path.join(DST, "scripts", f)
    t = open(p).read()
    t = t.replace("markdjones82/CKA-PREP-2025-v2", GH_USER + "/cka-mock-exam")
    t = t.replace("CKA-PREP-2025-v2", "cka-mock-exam").replace("CKA_PREP_DIR", "CKA_MOCK_DIR")
    t = t.replace("/custom-main/", "/main/")
    t = t.replace("Question-5-HPA", "Question-5-HPA")
    open(p, "w").write(t)


def edit(p, pairs):
    p = os.path.join(DST, p)
    t = open(p).read()
    for a, b in pairs:
        t = t.replace(a, b)
    open(p, "w").write(t)

p = os.path.join(DST, "Question-11-Gateway-API/LabSetUp.bash")
t = open(p).read()
if 'echo\necho "Next steps:"' in t:
    open(p, "w").write(t[:t.index('echo\necho "Next steps:"')])
edit("Question-1-Persistent-Volume/LabSetUp.bash", [('echo "   - Task: recreate PVC and deployment reusing existing PV (fill claimName in ~/inventory-deploy.yaml)"\n', "")])
edit("Question-15-Control-Plane/LabSetUp.bash", [("As expected, API server is down due to misconfigured etcd client port.", "The API server is not reachable.")])
edit("scripts/setup_question.sh", [("exec scripts/run-question.sh", "exec bash scripts/run-question.sh")])
for root, _, files in os.walk(DST):
    if "/.git" in root:
        continue
    for f in files:
        if f.endswith((".sh", ".bash")):
            os.chmod(os.path.join(root, f), 0o755)
print("[OK] Mock exam built in", DST)

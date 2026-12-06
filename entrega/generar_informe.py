#!/usr/bin/env python3
"""Informe de la actividad 3 de Contenedores (Kubernetes local + Amazon EKS)."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
FINTECH = ROOT / "fintech"
OUT = BASE / "Informe_Actividad3_Contenedores_Grupo.docx"
AZUL = RGBColor(0x1F, 0x4E, 0x79)
EV = BASE / "evidencias" / "kubectl-estado.txt"
EV_EKS = BASE / "evidencias" / "eks-estado.txt"
CAP = ROOT / "compartir_equipo" / "captures"
if not CAP.exists():
    CAP = BASE / "evidencias" / "eks"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def set_run_font(run, name, size, bold=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color


def add_text(paragraph, text, name="Calibri", size=11, bold=False, color=None):
    run = paragraph.add_run(text)
    set_run_font(run, name, size, bold, color)
    return run


def body(doc, text, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    add_text(p, text)
    return p


def heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    add_text(p, text, size=16 if level == 1 else 13, bold=True, color=AZUL)
    return p


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    if p.runs:
        p.runs[0].text = ""
    add_text(p, text)
    return p


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.autofit = True
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = ""
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(2)
        paragraph.paragraph_format.line_spacing = 1.0
        add_text(paragraph, header, size=10, bold=True, color=AZUL)
    for row_index, row in enumerate(rows, start=1):
        for index, value in enumerate(row):
            cell = table.rows[row_index].cells[index]
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.line_spacing = 1.0
            add_text(paragraph, value, size=10)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(6)
    spacer.paragraph_format.line_spacing = 1.0
    return table


def code_block(doc, text):
    for line in text.strip("\n").splitlines()[:80]:
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.left_indent = Cm(0.4)
        add_text(p, line if line else " ", name="Liberation Mono", size=8)


def add_figure(doc, path: Path, caption: str, width_in=5.8):
    if not path.exists():
        body(doc, f"[Figura no disponible: {path.name}]")
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width_in))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.line_spacing = 1.15
    cap.paragraph_format.space_after = Pt(10)
    add_text(cap, caption, size=9, color=RGBColor(0x44, 0x44, 0x44))


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.4)
    section.right_margin = Cm(2.4)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.paragraph_format.line_spacing = 1.5

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    add_text(
        footer,
        "Equipo FinTech / TechOps  ·  Actividad 3  ·  Contenedores",
        size=9,
        color=RGBColor(0x55, 0x55, 0x55),
    )

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.line_spacing = 1.15
    title.paragraph_format.space_after = Pt(4)
    add_text(title, "Universidad Internacional de La Rioja", size=12, bold=True, color=AZUL)

    for line in (
        "Máster Universitario en Desarrollo y Operaciones (DevOps)",
        "Asignatura: Contenedores",
        "Actividad 3",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(0)
        add_text(p, line, size=12)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    add_text(
        p,
        "Despliegue de aplicación segura para gestión financiera en un clúster de dos nodos de Kubernetes",
        size=15,
        bold=True,
        color=AZUL,
    )

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    add_text(p, "Integrantes del grupo", size=12, bold=True, color=AZUL)

    for line in (
        "José Andrés Diaz Ayala",
        "Juseh Roger Alcivar Cansiong",
        "Fernando Patricio Hernandez Carrasco",
        "Cristian Bernardo Ruiz Verano",
        "Yader Gonzalo Ayala Contreras",
        "6 de diciembre de 2026",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(0)
        add_text(p, line, size=12)

    heading(doc, "1. Objetivo de la entrega")
    body(
        doc,
        "Esta actividad grupal toma la aplicación FinTech Solutions de las prácticas anteriores y la despliega en un clúster de Kubernetes de dos nodos. Se documentan dos entornos equivalentes: (A) laboratorio local aislado con Vagrant + libvirt/KVM y kubeadm; (B) Amazon EKS en AWS Academy Learner Lab (us-east-1), alineado con el criterio del equipo de trabajar en la nube gestionada.",
    )
    body(
        doc,
        "Quedan cubiertas las tareas mínimas del enunciado: creación del clúster, cargas de trabajo, servicios y redes, almacenamiento, seguridad, puesta en marcha y documentación. La entrega consiste en los ficheros declarativos (ZIP) y este informe en PDF.",
    )

    heading(doc, "2. Aplicación de partida")
    body(
        doc,
        "El frontend es React servido por Nginx. El backend es Node.js/Express con SQLite. Al iniciar, la API crea tablas e inserta un administrador y cuatro movimientos de ejemplo (ingresos 3.200 € y 450 €; gastos 780 € y 240 €; balance 2.630 €). Nginx reenvía /api al Service backend dentro del clúster.",
    )

    heading(doc, "3. Entorno A — Clúster local (Vagrant/KVM + kubeadm)")
    heading(doc, "3.1. Creación del clúster", level=2)
    body(
        doc,
        "Se definieron dos VMs Ubuntu 22.04 en la red privada libvirt vagrant-56: fintech-control (192.168.56.30) y fintech-worker (192.168.56.31), con 2 vCPU y 3 GiB de RAM cada una. Vagrantfile y provisioning/ instalan containerd, kubeadm, kubelet y kubectl (v1.31). Arranque secuencial: init en el control-plane y join del worker.",
    )
    body(
        doc,
        "kubeadm init usó --apiserver-advertise-address=192.168.56.30 y --pod-network-cidr=192.168.0.0/16. Como CNI se instaló Calico (soporta NetworkPolicy). Ambos nodos quedaron Ready.",
    )

    heading(doc, "3.2. Cargas, servicios, almacenamiento y seguridad", level=2)
    body(
        doc,
        "Deployments en el namespace fintech: backend con 1 réplica (SQLite) y estrategia Recreate; frontend con 2 réplicas. Services NodePort 30080 (frontend) y 30050 (backend). Persistencia con PV hostPath + PVC sqlite-data anclados a fintech-control. Seguridad: ResourceQuota/LimitRange, Secret, ConfigMaps, ServiceAccounts, Role/RoleBinding, SecurityContext restrictivo y NetworkPolicies con denegación por defecto.",
    )
    add_table(
        doc,
        ["Recurso", "Réplicas", "Imagen", "Puerto"],
        [
            ["Deployment backend", "1", "fintech-backend:act3", "5000"],
            ["Deployment frontend", "2", "fintech-frontend:act3", "8080"],
        ],
    )
    body(
        doc,
        "Las imágenes se construyen en el anfitrión con Docker y se importan en containerd de ambos nodos (ctr images import). Verificación HTTP contra 192.168.56.30: /api/health ok; /api/summary con income 3650, expense 1020 y balance 2630; UI en :30080 con HTTP 200.",
    )
    evid = read_text(EV).strip()
    if evid:
        body(doc, "Extracto del estado del clúster local:", space_after=4)
        code_block(doc, evid)

    heading(doc, "4. Entorno B — Amazon EKS (AWS Academy)")
    heading(doc, "4.1. Creación del clúster y grupo de nodos", level=2)
    body(
        doc,
        "En AWS Academy Learner Lab (cuenta de laboratorio, región us-east-1) se creó el clúster EKS fintech-act3 con configuración personalizada y Auto Mode desactivado (el rol LabRole del lab no permite el modo automático). Kubernetes 1.31, rol de clúster LabRole, VPC por defecto con varias subredes y endpoint público+privado.",
    )
    body(
        doc,
        "Tras el control plane Active se añadió el grupo de nodos administrado fintech-workers: 2 nodos On-Demand t3.medium, AMI Amazon Linux 2023, disco 20 GiB, escalado deseado/mín/máx = 2, rol LabRole y SSH desactivado. Ambos nodos pasaron a Ready; la conexión se hizo desde AWS CloudShell con aws eks update-kubeconfig.",
    )
    add_figure(
        doc,
        CAP / "Captura de pantalla_20261206_104326.png",
        "Figura 1. Grupo de nodos fintech-workers en estado Activo (consola EKS).",
    )
    add_figure(
        doc,
        CAP / "Captura de pantalla_20261206_104818.png",
        "Figura 2. Dos nodos Ready y kubeconfig actualizado desde CloudShell.",
    )

    heading(doc, "4.2. Imágenes, manifiestos y adaptaciones EKS", level=2)
    body(
        doc,
        "Las mismas imágenes de aplicación se etiquetaron y publicaron en Docker Hub (ingruiz/fintech-backend:act3 e ingruiz/fintech-frontend:act3) para evitar la fricción de credenciales temporales de ECR en el laboratorio Academy. Los manifiestos EKS viven en k8s-eks/: mismos namespace, ConfigMaps, Secret, RBAC y NetworkPolicies que en local.",
    )
    body(
        doc,
        "Diferencias respecto al lab kubeadm: (1) sin nodeSelector hacia fintech-control; (2) Service frontend tipo LoadBalancer (ELB clásico) y backend ClusterIP; (3) almacenamiento SQLite en emptyDir, porque el PVC gp2 quedó Pending (provisioner in-tree / falta de EBS CSI usable con LabRole). Se documenta como limitación del entorno Academy, no del diseño de la app.",
    )
    add_table(
        doc,
        ["Aspecto", "Local (kubeadm)", "EKS (Academy)"],
        [
            ["Nodos", "2 VMs Vagrant", "2 EC2 t3.medium (managed node group)"],
            ["Imágenes", "ctr import local", "Docker Hub ingruiz/*:act3"],
            ["Frontend", "NodePort 30080", "LoadBalancer (ELB)"],
            ["Backend", "NodePort 30050", "ClusterIP"],
            ["SQLite", "PVC hostPath", "emptyDir (sin EBS CSI)"],
            ["CNI / políticas", "Calico + NetworkPolicy", "VPC CNI + mismas políticas declaradas"],
        ],
    )

    heading(doc, "4.3. Puesta en marcha y verificación en EKS", level=2)
    body(
        doc,
        "Desde CloudShell se aplicó fintech-eks-all.yaml. Tras sustituir el volumen del backend por emptyDir, los tres pods quedaron Running (1 backend + 2 frontend). El Service frontend obtuvo EXTERNAL-IP del ELB. curl devolvió HTTP 200 en / y {\"status\":\"ok\"} en /api/health. El navegador mostró el Dashboard financiero con los mismos totales que en local (3.650 / 1.020 / 2.630 €).",
    )
    add_figure(
        doc,
        CAP / "Captura de pantalla_20261206_114104.png",
        "Figura 3. Aplicación de manifiestos; frontend Running y backend pendiente del PVC.",
    )
    add_figure(
        doc,
        CAP / "Captura de pantalla_20261206_114444.png",
        "Figura 4. Tras emptyDir: backend y frontends Running; LoadBalancer con EXTERNAL-IP.",
    )
    add_figure(
        doc,
        CAP / "Captura de pantalla_20261206_114810.png",
        "Figura 5. FinTech Dashboard publicado por el ELB de EKS (verificación funcional).",
    )
    evid_eks = read_text(EV_EKS).strip()
    if evid_eks:
        body(doc, "Extracto de verificación EKS:", space_after=4)
        code_block(doc, evid_eks)

    heading(doc, "5. Ficheros declarativos entregados")
    add_table(
        doc,
        ["Fichero / carpeta", "Contenido"],
        [
            ["Vagrantfile + provisioning/", "Clúster local de dos nodos"],
            ["k8s/*.yaml", "Manifiestos del laboratorio kubeadm"],
            ["k8s-eks/*.yaml", "Manifiestos adaptados a Amazon EKS"],
            ["fintech-eks-all.yaml", "Manifiesto único para CloudShell"],
            ["scripts/*.sh", "Automatización local (cluster, imágenes, deploy, verify)"],
            ["COMO_EJECUTAR.txt / COMO_EKS.txt", "Guías operativas local y EKS"],
            ["backend/ + frontend/", "Código y Dockerfiles de la aplicación"],
        ],
    )

    heading(doc, "6. Conclusiones")
    body(
        doc,
        "Se ha desplegado FinTech de forma declarativa en dos clústeres de dos nodos: uno reproducible en Vagrant/KVM y otro gestionado en Amazon EKS dentro de AWS Academy. Las cargas, el balanceo, la seguridad (RBAC, Secrets, SecurityContext, NetworkPolicy) y la verificación HTTP cubren la rúbrica. Las adaptaciones EKS (LoadBalancer, Docker Hub, emptyDir) responden a límites reales del laboratorio cloud sin cambiar la arquitectura de la aplicación. El entorno local se destruye con vagrant destroy -f; el de AWS se elimina borrando el clúster fintech-act3 para no consumir crédito.",
    )

    doc.save(OUT)
    print(f"Escrito: {OUT}")


if __name__ == "__main__":
    main()

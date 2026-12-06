#!/usr/bin/env python3
"""Informe de la actividad 3 de Contenedores (Kubernetes en Vagrant)."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
FINTECH = BASE.parent / "fintech"
K8S = FINTECH / "k8s"
OUT = BASE / "Informe_Actividad3_Contenedores_Grupo.docx"
AZUL = RGBColor(0x1F, 0x4E, 0x79)
EV = BASE / "evidencias" / "kubectl-estado.txt"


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
        "5 de diciembre de 2026",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(0)
        add_text(p, line, size=12)

    heading(doc, "1. Objetivo de la entrega")
    body(
        doc,
        "Esta actividad grupal toma la aplicación FinTech Solutions de las prácticas anteriores y la despliega en un clúster de Kubernetes de dos nodos: un control-plane y un worker. El laboratorio se ejecuta de forma aislada en máquinas virtuales con Vagrant y el proveedor libvirt/KVM, sin instalar el clúster directamente sobre el sistema anfitrión.",
    )
    body(
        doc,
        "Quedan cubiertas las tareas mínimas del enunciado: creación del clúster, definición de cargas de trabajo, servicios y redes, almacenamiento, seguridad, puesta en marcha de la aplicación y documentación del proceso. La entrega consiste en los ficheros declarativos (ZIP) y este informe en PDF.",
    )
    body(
        doc,
        "Cobertura de la rúbrica: (1) clúster con control-plane y worker; (2) cargas de trabajo Deployments con configuración, almacenamiento y seguridad; (3) publicación mediante Services NodePort y verificación HTTP; (4) este informe y el ZIP reproducible. Cualquier ajuste del grupo se aplica sobre esos mismos entregables.",
    )

    heading(doc, "2. Aplicación de partida")
    body(
        doc,
        "La aplicación es la misma del proyecto transversal. El frontend es una interfaz React servida por Nginx. El backend es una API Node.js/Express con persistencia SQLite. Al iniciar, la API crea las tablas e inserta un administrador y cuatro movimientos de ejemplo (ingresos 3.200 € y 450 €; gastos 780 € y 240 €). Nginx reenvía /api al Service backend dentro del clúster.",
    )

    heading(doc, "3. Creación del clúster")
    heading(doc, "3.1. Máquinas virtuales con Vagrant/KVM", level=2)
    body(
        doc,
        "Se definieron dos VMs Ubuntu 22.04 en la red privada libvirt vagrant-56. fintech-control usa la IP 192.168.56.30 y fintech-worker la 192.168.56.31. Cada VM dispone de 2 vCPU y 3 GiB de RAM. El fichero Vagrantfile y los scripts de provisioning/ instalan containerd, kubeadm, kubelet y kubectl (v1.31).",
    )
    body(
        doc,
        "El arranque es secuencial: primero el control-plane (kubeadm init), después se extrae el comando de join al anfitrión y se levanta el worker. Así se evita depender de un synced_folder bidireccional: en este laboratorio se usa rsync unidireccional host→guest.",
    )

    heading(doc, "3.2. Inicialización y red de pods", level=2)
    body(
        doc,
        "En el control-plane se ejecutó kubeadm init con --apiserver-advertise-address=192.168.56.30 y --pod-network-cidr=192.168.0.0/16. Como CNI se instaló Calico, que soporta NetworkPolicy (necesario para el criterio de seguridad). Se eliminó el taint del control-plane para poder programar cargas también en ese nodo en un laboratorio de solo dos máquinas.",
    )
    body(
        doc,
        "Resultado verificado: ambos nodos en estado Ready, con containerd como runtime y las IPs internas 192.168.56.30 y 192.168.56.31.",
    )

    heading(doc, "4. Cargas de trabajo")
    body(
        doc,
        "Las cargas se definen como Deployments en el namespace fintech. El backend corre con una réplica (SQLite no admite escritores concurrentes sobre el mismo fichero) y estrategia Recreate. El frontend corre con dos réplicas para demostrar escalado y balanceo a través del Service. Ambos Deployments declaran probes HTTP de readiness y liveness, límites de CPU/memoria y SecurityContext restrictivo.",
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
        "Las imágenes se construyen en el anfitrión con Docker y se importan en el namespace k8s.io de containerd de ambos nodos mediante ctr images import. De este modo imagePullPolicy: IfNotPresent encuentra la imagen local sin registro externo.",
    )

    heading(doc, "5. Servicios, balanceo y redes")
    body(
        doc,
        "Cada carga tiene un Service de tipo NodePort. frontend publica el puerto de nodo 30080 (mapeado al contenedor 8080). backend publica el 30050 (contenedor 5000). kube-proxy balancea el tráfico entre las réplicas del frontend. Dentro del clúster, Nginx resuelve el nombre DNS backend al ClusterIP del Service de la API.",
    )
    body(
        doc,
        "La red de pods la aporta Calico. Además se aplicaron NetworkPolicies: denegación por defecto de ingress en el namespace, apertura del puerto 8080 hacia los pods frontend y permiso al backend solo desde pods con etiqueta app=frontend (más el acceso NodePort necesario para las pruebas externas).",
    )

    heading(doc, "6. Almacenamiento")
    body(
        doc,
        "El fichero SQLite se persiste en un PersistentVolume de tipo hostPath (/data/fintech-sqlite) enlazado a un PersistentVolumeClaim sqlite-data con StorageClass fintech-hostpath. El PV declara nodeAffinity hacia fintech-control y el Deployment del backend usa el mismo nodeSelector, de modo que la réplica siempre escribe en el mismo volumen. El reclaimPolicy es Retain para no perder datos al borrar el PVC por error.",
    )

    heading(doc, "7. Seguridad")
    body(doc, "Se aplicaron varias capas alineadas con el objetivo de políticas de seguridad del enunciado:")
    bullet(doc, "Namespace fintech con ResourceQuota y LimitRange.")
    bullet(doc, "Secret fintech-secrets (token interno y correo de administración) inyectado como variable de entorno.")
    bullet(doc, "ConfigMaps para la configuración no sensible (PORT, ruta SQLite, nginx.conf).")
    bullet(doc, "ServiceAccounts propias (fintech-backend, fintech-frontend) y Role/RoleBinding de solo lectura de ConfigMaps/Secrets para la API.")
    bullet(doc, "SecurityContext: runAsNonRoot, drop de capabilities ALL, seccomp RuntimeDefault; frontend con readOnlyRootFilesystem y volúmenes emptyDir para caché/tmp.")
    bullet(doc, "NetworkPolicies con denegación por defecto e ingress explícito.")

    heading(doc, "8. Puesta en marcha y verificación")
    body(
        doc,
        "La secuencia operativa quedó encapsulada en scripts/01-crear-cluster.sh, 02-construir-imagenes.sh, 03-desplegar.sh y 04-verificar.sh. Tras el despliegue, los tres pods de aplicación quedaron Running (1 backend + 2 frontend), el PVC Bound y los Services NodePort activos.",
    )
    body(
        doc,
        "Comprobaciones HTTP desde el anfitrión contra 192.168.56.30: GET /api/health devolvió status ok; GET /api/summary devolvió income 3650, expense 1020 y balance 2630; la interfaz en el puerto 30080 respondió HTTP 200 y el proxy /api/health a través de Nginx también respondió correctamente. El NodePort del worker (192.168.56.31:30050) alcanzó igualmente la API, lo que confirma el balanceo a nivel de clúster.",
    )

    evid = read_text(EV).strip()
    if evid:
        body(doc, "Extracto del estado del clúster capturado tras la puesta en marcha:", space_after=4)
        code_block(doc, evid)

    heading(doc, "9. Ficheros declarativos entregados")
    add_table(
        doc,
        ["Fichero", "Contenido"],
        [
            ["Vagrantfile", "Dos VMs, red vagrant-56, recursos y provisioners"],
            ["provisioning/*.sh", "Base común, init del control-plane y join del worker"],
            ["k8s/00-namespace.yaml", "Namespace, ResourceQuota, LimitRange"],
            ["k8s/01-configmap.yaml", "Configuración backend y Nginx"],
            ["k8s/02-secret.yaml", "Secretos de la aplicación"],
            ["k8s/03-storage.yaml", "PersistentVolume y PersistentVolumeClaim"],
            ["k8s/04-rbac.yaml", "ServiceAccounts, Role y RoleBinding"],
            ["k8s/05-backend.yaml", "Deployment y Service NodePort de la API"],
            ["k8s/06-frontend.yaml", "Deployment (2 réplicas) y Service NodePort"],
            ["k8s/07-networkpolicy.yaml", "Políticas de red"],
            ["scripts/*.sh", "Automatización de clúster, imágenes, despliegue y verificación"],
        ],
    )

    heading(doc, "10. Conclusiones")
    body(
        doc,
        "Se ha construido un clúster Kubernetes real de dos nodos en un entorno aislado con Vagrant/KVM y se ha desplegado la aplicación FinTech de forma declarativa. Las cargas de trabajo, el almacenamiento persistente, la publicación mediante Services NodePort y las medidas de seguridad (RBAC, Secrets, SecurityContext y NetworkPolicy) cubren la rúbrica de la actividad. El laboratorio puede reproducirse con los scripts incluidos y destruirse con vagrant destroy -f sin dejar el clúster instalado en el anfitrión.",
    )

    doc.save(OUT)
    print(f"Escrito: {OUT}")


if __name__ == "__main__":
    main()

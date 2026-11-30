# PEMA Dedicated Runtime Environment (`tools/pema/runtime`)

This folder contains the isolated, reproducible runtime environment packaged directly with the **PEMA environmental DNA metabarcoding analysis Nextflow workflow** ([hariszaf/pema](https://github.com/hariszaf/pema)).

---

## 1. Specifications

- **Tool Path**: [`tools/pema`](../)
- **Environment Path**: [`tools/pema/runtime`](./)
- **Primary Runtime**: Python 3.12 with Nextflow & YAML workflow engines
- **Docker Image**: `vre-bio-pema-runtime:latest`
- **Docker Container**: `VRE-BIO-pema-runtime-container`
- **Data Volume**: `VRE-BIO-pema-runtime-data`
- **Scientific Stack**: `pyyaml`, `curl`, `procps`

---

## 2. Quickstart Execution

### Docker Container (Recommended)

#### Windows (PowerShell):
```powershell
cd tools/pema/runtime
./run_runtime.ps1
```

#### Linux / macOS (Bash):
```bash
cd tools/pema/runtime
chmod +x run_runtime.sh
./run_runtime.sh
```

#### Docker Compose:
```bash
cd tools/pema/runtime
docker compose up
```

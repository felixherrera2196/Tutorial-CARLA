# 1. Driver de la tarjeta NVIDIA

[⬅️ Anterior](00_requisitos.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 2. Instalar CARLA](02_instalar_carla.md)

---

## 🎯 Objetivo

- [ ] Tener el driver NVIDIA **550 o superior** funcionando.
- [ ] En laptops con dos gráficas, saber activar la NVIDIA para CARLA.

> 💡 Si ya seguiste el [tutorial de la ZED 2i](https://github.com/felixherrera2196/Tutorial-ZED2i),
> ya tienes el driver 580 o superior: **este capítulo ya está hecho**. Solo revisa el paso 1.

---

## 🧠 ¿Por qué el driver?

CARLA usa la GPU para dos cosas: **dibujar el mundo** (Unreal Engine 5 con Vulkan) y
**simular sensores** (cámaras, y en parte el LiDAR). Sin el driver propietario de NVIDIA,
Ubuntu usa el driver libre `nouveau`, que no sirve para esto.

CARLA 1.0 **no necesita CUDA**: solo el driver y Vulkan.

---

## 🛠️ Paso a paso

### Paso 1 · Revisa qué tienes

```bash
lspci | grep -i nvidia     # ¿Linux ve la tarjeta?
nvidia-smi                 # ¿hay driver cargado?
```

- Si `nvidia-smi` muestra una tabla con tu GPU y un driver **550 o superior**, salta al paso 4.
- Si dice `command not found` o `NVIDIA-SMI has failed`, sigue con el paso 2.

### Paso 2 · Instala el driver recomendado

```bash
sudo apt update && sudo apt -y upgrade
sudo apt -y install build-essential dkms linux-headers-$(uname -r)

ubuntu-drivers devices          # muestra los drivers disponibles
sudo ubuntu-drivers install     # instala el recomendado
# o uno específico:
# sudo apt -y install nvidia-driver-580
```

> ⚠️ Si `ubuntu-drivers devices` recomienda uno menor a 550, instala explícitamente uno más
> nuevo (`nvidia-driver-570` o `nvidia-driver-580`).

### Paso 3 · Reinicia y verifica

```bash
sudo reboot
# después del reinicio:
nvidia-smi
```

> ⚠️ **Secure Boot:** si al reiniciar aparece una pantalla azul de *MOK management*, elige
> **Enroll MOK** y escribe la contraseña que pusiste durante la instalación. Si no lo haces,
> el driver no carga.

### Paso 4 · Vulkan

Unreal Engine 5 dibuja con Vulkan. Revisa que vea la NVIDIA:

```bash
sudo apt -y install vulkan-tools
vulkaninfo --summary | grep -i -A2 "deviceName"
```

Debe aparecer tu GPU NVIDIA.

### Paso 5 · Laptops con dos gráficas (Intel/AMD + NVIDIA)

En modo `on-demand` (el de fábrica) Ubuntu dibuja con la gráfica integrada y CARLA puede
no abrir, verse negro o ir muy lento. Antes de usar CARLA:

```bash
prime-select query          # si ya dice "nvidia", no hagas nada
sudo prime-select nvidia
sudo reboot
```

Al terminar, para ahorrar batería:

```bash
sudo prime-select on-demand
sudo reboot
```

> 💡 Si tienes `supergfxctl` (laptops ASUS), usa `supergfxctl -m AsusMuxDgpu` en vez de
> `prime-select nvidia`, y `supergfxctl -m Hybrid` para regresar.

---

## ✅ Listo para continuar cuando

- `nvidia-smi` muestra tu GPU con driver **550 o superior**.
- `vulkaninfo --summary` muestra la NVIDIA.
- En laptop con dos GPUs, `prime-select query` dice `nvidia`.

[⬅️ Anterior](00_requisitos.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 2. Instalar CARLA](02_instalar_carla.md)

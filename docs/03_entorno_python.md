# 3. Entorno de Python y cliente de CARLA

[⬅️ Anterior](02_instalar_carla.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 4. Primer recorrido](04_primer_recorrido.md)

---

## 🎯 Objetivo

- [ ] Crear el entorno virtual `~/carla_venv`.
- [ ] Instalar el cliente `carla` **de la misma versión que el servidor**.
- [ ] Comprobar que Python se conecta al simulador.

> 📦 **¿Con o sin el repositorio?** Cada paso trae dos opciones: usar los scripts del
> repositorio o escribir los comandos tú mismo. El resultado es el mismo.

---

## 🧠 ¿Por qué un entorno virtual?

Un *venv* es una carpeta con su propio Python y sus propios paquetes. Así lo que instales
para CARLA no choca con ROS 2 ni con otros proyectos (por ejemplo, el `~/zed_venv`).

> ⚠️ **Cliente y servidor deben ser de la misma versión.** Un cliente 0.9.15 no funciona
> con un servidor 1.0. Por eso el cliente se instala desde el *wheel* que viene dentro del
> paquete, o desde PyPI con la versión exacta.

---

## 🛠️ Paso a paso

### Paso 1 · Crea el entorno

*Opción A — con el repositorio (todo de una vez):*

```bash
cd Tutorial-CARLA
bash scripts/02_crear_entorno_python.sh
```

*Opción B — a mano:*

```bash
sudo apt -y install python3-venv python3-pip
python3 -m venv ~/carla_venv
source ~/carla_venv/bin/activate
python -m pip install --upgrade pip
pip install numpy "opencv-python>=4.8"
```

> 💡 Cada vez que abras una terminal nueva: `source ~/carla_venv/bin/activate`.
> Verás `(carla_venv)` al inicio del prompt.

### Paso 2 · Instala el cliente de CARLA

*(La opción A ya lo hizo.)* A mano, busca el *wheel* para tu Python (3.12 en Ubuntu 24.04 → `cp312`):

```bash
ls ~/carla/PythonAPI/carla/dist/
pip install ~/carla/PythonAPI/carla/dist/carla-1.0-cp312-*.whl
```

Si no hay *wheel* para tu versión de Python, usa PyPI:

```bash
pip install carla==1.0
```

Y los requisitos de los ejemplos oficiales (para `manual_control.py`):

```bash
pip install -r ~/carla/PythonAPI/examples/requirements.txt
```

### Paso 3 · Verifica

Con el servidor corriendo en la **🖥️ Terminal 1** (`bash scripts/03_lanzar_carla.sh`), en la **🖥️ Terminal 2**:

*Opción A:*

```bash
source ~/carla_venv/bin/activate
python python/00_verificar_entorno.py
```

*Opción B:*

```bash
python -c "import carla; c = carla.Client('localhost', 2000); c.set_timeout(10); print('cliente', c.get_client_version(), '| servidor', c.get_server_version())"
```

Resultado esperado (las versiones deben coincidir):

```text
[OK]    numpy 2.x
[OK]    cv2 4.x
[OK]    carla
[OK]    Servidor CARLA 1.0 | cliente 1.0
        Mapa cargado: Carla/Maps/Town10HD_Opt
```

---

## ✅ Listo para continuar cuando

- `python python/00_verificar_entorno.py` dice `[OK]` en todo y las versiones coinciden.

[⬅️ Anterior](02_instalar_carla.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 4. Primer recorrido](04_primer_recorrido.md)

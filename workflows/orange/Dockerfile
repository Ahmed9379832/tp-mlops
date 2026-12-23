# Orange + add-on Explain dans un conteneur Linux (TP 8, etape 12).
# Utile quand Smart App Control bloque les composants compiles d'Orange sous Windows.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends xvfb libgl1 libegl1 libglib2.0-0 \
    libfontconfig1 libdbus-1-3 libxkbcommon0 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-keysyms1 \
    libxcb-shape0 libxcb-xinerama0 libxcb-randr0 libxcb-render-util0 libxcb-image0 libgomp1 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
# xgboost complet telecharge des bibliotheques GPU inutiles ici : on installe xgboost-cpu (meme module)
# et un paquet vide nomme xgboost pour satisfaire la dependance d'Orange.
RUN mkdir /vide && printf '[project]\nname = "xgboost"\nversion = "3.0.0"\n[tool.setuptools]\npy-modules = []\n' > /vide/pyproject.toml \
    && pip install --no-cache-dir --timeout 120 --retries 10 xgboost-cpu /vide
RUN pip install --no-cache-dir --timeout 120 --retries 10 orange3==3.41.0 orange3-explain==0.6.11 PyQt6
WORKDIR /tp

#!/bin/bash
# Bilig motoru: llama.cpp'nin llama-server'ı, Debian 13 içinde (glibc aynı olsun diye) derlenir.
# Kullanım (debian:trixie kapsayıcısında): motor-derle.sh <mimari> <llama.cpp etiketi> <çıktı dizini> [beklenen commit]
# İşlemci: bütün çeşitler (eski Core 2'den yeni işlemcilere) ayrı kitaplık olarak derlenir, açılışta en iyisi seçilir.
# Ekran kartı (amd64): Vulkan arka ucu; kart ya da sürücü yoksa motor kendiliğinden işlemciyle çalışır.
set -euxo pipefail
MIMARI="$1"; ETIKET="$2"; CIKTI="$3"; COMMIT="${4:-}"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends build-essential cmake git ca-certificates xz-utils >/dev/null
VULKAN=OFF
if [ "$MIMARI" = amd64 ]; then
  apt-get install -y -qq --no-install-recommends libvulkan-dev glslc spirv-headers >/dev/null
  VULKAN=ON
fi
G="$(mktemp -d)"
git clone -q --depth 1 --branch "$ETIKET" https://github.com/ggml-org/llama.cpp "$G/llama.cpp"
if [ -n "$COMMIT" ] && [ "$(git -C "$G/llama.cpp" rev-parse HEAD)" != "$COMMIT" ]; then echo "llama.cpp etiketi taşınmış"; exit 1; fi
cmake -S "$G/llama.cpp" -B "$G/b" -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_BACKEND_DL=ON \
  -DGGML_CPU_ALL_VARIANTS=ON -DGGML_OPENMP=OFF -DGGML_VULKAN="$VULKAN" -DLLAMA_CURL=OFF \
  -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON -DCMAKE_INSTALL_RPATH='$ORIGIN' >/dev/null
cmake --build "$G/b" -j"$(nproc)" >/dev/null
M="$G/paket/motor"; mkdir -p "$M"
cp "$G/b/bin/llama-server" "$M/"

find "$G/b" -name 'lib*.so*' \( -type f -o -type l \) -exec cp -P {} "$M/" \;
strip --strip-unneeded "$M/llama-server" "$M"/*.so* 2>/dev/null || true
cp "$G/llama.cpp/LICENSE" "$M/LICENSE-llama.cpp"
echo "$ETIKET ${COMMIT}" > "$M/SURUM"
ls -la "$M"
# Eksik kitaplık yok mu, çalışıyor mu
if ldd "$M/llama-server" | grep "not found"; then echo "eksik kitaplık"; exit 1; fi
"$M/llama-server" --version
"$M/llama-server" --list-devices || true
mkdir -p "$CIKTI"
tar -C "$G/paket" -cJf "$CIKTI/bilig-motor-$MIMARI.tar.xz" motor
(cd "$CIKTI" && sha256sum "bilig-motor-$MIMARI.tar.xz" > "bilig-motor-$MIMARI.tar.xz.sha256")
ls -la "$CIKTI"

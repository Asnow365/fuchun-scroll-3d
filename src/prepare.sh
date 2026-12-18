#!/usr/bin/env bash
set -euo pipefail
mkdir -p data demo/cache media checks
fetch(){
  test -s "$1" && return 0
  curl -fLsS --retry 3 "$2" -o "$1.tmp" && mv "$1.tmp" "$1"
}
for x in 119 120;do
 for y in 29 30;do
    tile=Copernicus_DSM_COG_10_N${y}_00_E${x}_00_DEM
    fetch data/d${y}_${x}.tif "https://copernicus-dem-30m.s3.amazonaws.com/$tile/$tile.tif" &
    wx=$((x/3*3));wy=$((y/3*3))
    fetch data/w${wy}_${wx}.tif "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N${wy}E${wx}_Map.tif" &
 done
 wait
done
if test -f src/inputs.sha256;then sha256sum -c src/inputs.sha256;else sha256sum data/[dw]??_???.tif>data/hashes;fi
crs='+proj=tmerc +lon_0=119.83 +lat_0=29.821 +k=1 +datum=WGS84 +units=m +no_defs'
for k in d w;do
 gdalbuildvrt -q -overwrite data/$k.vrt data/$k??_???.tif
 alg=bilinear
 if test "$k" = w;then alg=mode;fi
 gdalwarp -q -t_srs "$crs" -te -42015 -36015 42015 36015 -tr 30 30 -r "$alg" -overwrite data/$k.vrt data/$k.tif
done

# TCP Oyunu eğitici

**Describes:** `source/tcpgame/app`, `source/tcpgame/protocol`, `tests/support/sample_run.py`

İngilizce sürüm: [tutorial.md](tutorial.md).

İki program, bir sunucu ve bir istemci, sırayla dört sayıdan oluşan paketler gönderir: `seq`,
`ack`, `rwnd` ve `length`. Her paket TCP'de mümkün olmalıdır. Tuzak olarak imkânsız bir paket
gönderebilirsin. Karşı taraf kaçırırsa ya da sen onun tuzağını yakalarsan puan alırsın.

## 1. Kurulum

Python 3.12 veya üstü gerekir. Deponun kök dizininde çalıştır:

Windows:

```
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

Linux, macOS:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Artık `tcpgame --help` çalışır. `python -m tcpgame` aynı komuttur.

## 2. Maçı başlat

İki terminal aç ve ikisinde de ortamı etkinleştir.

**İki oyuncu:**

```
tcpgame serve
tcpgame connect
```

**Makineye karşı** (demo ayarında tuzaklar ve kayıp taklidi kapalıdır):

```
tcpgame serve --player machine --no-traps --no-pretend
tcpgame connect
```

Makine iki programdan biri olabilir. İlk hamleyi her zaman istemci yapar.

| Seçenek | Anlamı |
| --- | --- |
| `--port 5000`, `--host 127.0.0.1` | Dinlenecek ya da bağlanılacak adres |
| `--time-limit 60` | Cevap süresi, saniye (yalnız `serve`) |
| `--player machine` | Bu tarafı program oynar |
| `--no-traps`, `--no-pretend` | Makine tuzak kurmaz, kayıp taklidi yapmaz |
| `--max-length 10` | Demo makinesi: `min(10, boş pencere)` gönderir, rwnd 100 kalır (`--player machine --no-pretend` ister) |
| `--seed 1` | Makine her çalıştırmada aynı hamleleri yapar |
| `--show-graph` | Zaman çizelgesini canlı çizen pencere |
| `--graph YOL`, `--log YOL` | Varsayılan `out/game-<taraf>.png` ve `out/match-<taraf>.log` |

Bekleyen taraf, süre her dolduğunda bir puan kaybeder. Hamleler arasında anlatım yapacaksan
sunucuyu `--time-limit 600` gibi uzun bir süreyle başlat.

İki bilgisayarda oynamak için sunucuyu `--host 0.0.0.0` ile başlat, istemciye sunucunun adresini
ver: `tcpgame connect --host 192.168.1.20`.

## 3. Hamle yaz

| Yazdığın | Sonuç |
| --- | --- |
| `10 20 100 10` | `seq=10 ack=20 rwnd=100 len=10` gönderir |
| `error` | Karşı tarafın (ya da senin) imkânsız bir şey gönderdiğini bildirir |
| `history` | Geçerli paketleri listeler |
| `help` | Komutları gösterir |
| `quit` | Maçı bitirir, sıra beklemez |

`Ctrl+C` de maçı düzgün bitirir. İkinci `Ctrl+C` hemen durdurur.

Ekran bir paketin geçerli olup olmadığını söylemez. Ancak bir karar paketi iptal ettikten sonra
bozulan kuralı yazar.

## 4. Geçerli paket kur

İki taraf da `seq 0`, `ack 0`, `rwnd 100` ile başlar.

| Değer | Ne yazılır |
| --- | --- |
| `seq` | Son `seq + len` değerin. Karşıdan üç tekrar `ack` geldiyse o `ack`'teki sayı |
| `ack` | Karşıdan kabul ettiğin verinin sonu (`seq + len`) ya da önceki `ack`'in |
| `rwnd` | En az önceki `rwnd` eksi bu `ack`'in yeni onayladığı bayt; büyüğü serbest |
| `len` | 1 ile `karşının ack'i + karşının rwnd'si - senin seq'in` arası |

Örnek, sen istemcisin:

```
sen:    0 0 100 10      0-9 baytları
sunucu: 0 10 100 20     0-9 baytlarını aldı, kendi 0-19'unu gönderir
sen:    10 20 100 10    seq 10'dan sürer, ack 20 onun verisini onaylar
```

**Kayıp taklidi** kurala uygundur: önceki `ack`'ini tekrarlarsın. Puan getirmez.

**Üç tekrar ACK**, onaylanmamış veri varken aynı `ack`'in dört kez gelmesidir. Gönderen o zaman,
daha erken değil, o bayta döner ve oradan itibaren her şeyi sıra başına bir paketle yeniden
gönderir (Go-Back-N).

**rwnd = 0.** Pencereyi kapatan taraf yeniden oynar ve gecikirse puanı o kaybeder. Engellenen
taraf bekleyebilir, `error` diyebilir ya da bir baytlık yoklama (probe) gönderebilir.

## 5. ERROR ve puan

| Olan | Puan |
| --- | --- |
| Karşının imkânsız paketini `error` ile yakalarsın | +1 |
| Senin imkânsız paketin kaçırılır ve `error` ile sen bildirirsin | +1 |
| Kimse fark etmez ve sen sıradaki paketini gönderirsin | ikiniz de -1 |
| `error` dersin ama imkânsız paket yoktur | -1 |
| Süresinde cevap vermezsin | -1 |

İlk üç durumda imkânsız paketten sonraki her şey iptal olur ve o paketi gönderen son geçerli
durumdan yeniden oynar. Yanlış `error` sonrası, yeniden `error` demeden önce bir paket göndermen
gerekir. Son paket seninse `error` diyemezsin.

## 6. Demo akışı, iki oyuncu

`tcpgame serve --time-limit 30` ve `tcpgame connect` çalıştır. `İ` istemci, `S` sunucudur. Aynı
oyun `python -m tests.support.sample_run` ile kendiliğinden oynanır; log ve grafik
`out/sample/out` altına yazılır.

| # | Kim | Yaz | Gösterdiği |
| --- | --- | --- | --- |
| 1 | İ | `0 0 100 10` | Durum 1: normal veri alışverişi |
| 2 | S | `0 10 100 20` | |
| 3 | İ | `10 20 100 10` | |
| 4 | S | `20 20 100 10` | |
| 5 | İ | `20 30 100 10` | Durum 2: sunucu bu paketi "kaybeder" |
| 6 | S | `30 20 100 5` | ack yine 20, tekrar 1 |
| 7 | İ | `30 35 100 10` | |
| 8 | S | `35 20 100 5` | tekrar 2 |
| 9 | İ | `40 40 100 10` | |
| 10 | S | `40 20 100 5` | tekrar 3 |
| 11 | İ | `20 45 100 10` | Durum 3: 20. bayta dönüş |
| 12 | S | `45 30 100 5` | |
| 13 | İ | `30 50 100 10` | sıradaki parça yeniden |
| 14 | S | `50 40 100 5` | |
| 15 | İ | `40 55 100 10` | sonraki parça |
| 16 | S | `55 50 100 5` | |
| 17 | İ | `50 60 100 100` | Durum 4: 100 bayt doldur |
| 18 | S | `60 150 0 5` | pencere kapandı |
| 19 | S | 30 sn bekle | pencereyi kapatan sunucu puan kaybeder |
| 20 | İ | `150 65 100 1` | sıfır pencere yoklaması |
| 21 | S | `65 151 50 5` | pencere 50 ile açılır |
| 22 | İ | `151 70 100 30` | istemci 50'yi aşmaz |
| 23 | S | `70 181 100 5` | |
| 24 | İ | `181 75 60 10` | Durum 5: pencere fazla küçüldü, imkânsız |
| 25 | S | `error` | yakalandı, sunucu +1 |
| 26 | İ | `181 75 100 10` | yeniden gönderir |
| 27 | S | `error` | yanlış error, sunucu -1 |
| 28 | S | `75 191 100 5` | |
| 29 | İ | `999 80 100 10` | Durum 6, senaryo 2: imkânsız |
| 30 | S | `80 191 100 5` | sunucu kaçırır |
| 31 | İ | `error` | istemci kendi paketini bildirir, +1 |
| 32 | İ | `191 85 100 10` | Senaryo 3: imkânsız |
| 33 | S | `80 191 100 5` | kaçırıldı |
| 34 | İ | `201 85 100 10` | yine kaçırıldı, ikisi de -1 |
| 35 | İ | `191 80 100 10` | oyun sürer |
| 36 | S | `80 201 100 5` | |

Son skor: sunucu -2, istemci 0.

## 7. Demo akışı, makineye karşı

`tcpgame serve --player machine --no-traps --no-pretend --seed 1` ve `tcpgame connect` çalıştır.
`--seed 1` ile makine aşağıdaki cevapları verir. Sen yalnız istemcinin satırlarını yazarsın.

| Sen yazarsın | Makine cevaplar (`seq ack rwnd len`) | Gösterdiği |
| --- | --- | --- |
| `0 0 100 10` | `0 10 92 19` | Durum 1 |
| `10 0 100 10` | `19 20 84 9` | kayıp taklidi: tekrar 1 |
| `20 0 100 10` | `28 30 77 16` | tekrar 2 |
| `30 0 100 10` | `0 40 95 16` | Durum 2: tekrar 3, makine 0'a döner |
| `40 16 100 10` | `16 50 97 7` | Durum 3: sırayla yeniden gönderir |
| `50 23 100 10` | `23 60 88 16` | |
| `60 39 100 10` | `39 70 78 13` | |
| `999 52 100 10` | `ERROR` | Durum 5: makine +1 |
| `70 52 100 10` | `52 80 95 20` | |
| `error` | cevap yok | yanlış error, sen -1 |
| `80 72 80 10` | `72 90 85 15` | Durum 4: pencere onayladığın kadar küçülür |
| `90 87 65 10` | `87 100 83 8` | |
| `100 95 57 10` | `95 110 91 4` | |
| `110 99 53 10` | `99 120 91 1` | |
| `120 100 52 10` | `100 130 81 1` | |
| `130 101 51 10` | `101 140 91 18` | |
| `140 119 33 10` | `119 150 81 13` | |
| `150 132 20 10` | `132 160 92 7` | |
| `160 139 13 10` | `139 170 95 12` | |
| `170 151 1 10` | `151 180 85 1` | |
| `180 152 0 10` | cevap yok | rwnd 0: makine engellendi, sıra sende |
| `190 152 100 1` | bir paket | pencere açılır, makine devam eder |

Gerçek demoda paketleri hoca söyler; değerleri 4. bölümdeki tabloyla hesapla.

### Demo makinesi

Hocanın makinesi yukarıdaki `--seed 1` makinesinden daha basittir: sırayla gelen her paketi kabul
eder, `rwnd` değerini 100'de tutar ve `min(en uzun uzunluk, boş pencere)` bayt gönderir. Pencere
kapalıysa hiçbir şey göndermez. En uzun uzunluğu sıranda söylerler:

```
tcpgame serve --port 5000 --player machine --no-traps --no-pretend --max-length 10 --time-limit 10 --graph out/auto-server.png --log out/auto-server.log
tcpgame connect --port 5000 --graph out/auto-client.png --log out/auto-client.log
```

İki oyunculu çift için `--port 5001` ve başka dosya adları kullan; yoksa iki çift birbirinin
grafiğini ve günlüğünü ezer. `--max-length` değişince iki auto programını da yeniden başlat.
Makinenin `seq ack rwnd len` paketine cevabı sabittir: `seq` kendi sıradaki baytı, `ack` senin
`seq + len` değerin, `rwnd` 100 ve `len` = `min(en uzun uzunluk, senin ack + senin rwnd - onun seq)`.
`rwnd 0` ile pencereyi kapatırsan makine susar, sıra sendedir; 10 sn geçerse puanı sen kaybedersin.

## 8. Zaman çizelgesini oku

Zaman, istemci çizgisi ile sunucu çizgisi arasında yukarıdan aşağı akar.

| Görünüm | Anlamı |
| --- | --- |
| Mavi ok | Paket |
| Mor ok | Tekrar ACK |
| Turuncu ok | Yeniden gönderim |
| Kırmızı ok ya da çarpı | `ERROR` ya da süre aşımı |
| Gri kesikli ok | Bir kararla iptal edildi |

## 9. Kodu anlat

| `source/tcpgame` altında | Cevapladığı soru | Anlatan |
| --- | --- | --- |
| `protocol` | Bir taraf ne gönderebilir? Paket hangi kuralı bozar? | Samed Can Canbeyli |
| `game` | Sıra kimde, `error` kaç puan? | Boran Cem Göksu |
| `session`, `net`, `app` | İki program nasıl aynı durumda kalır? | Başar Metin |
| `players`, `console`, `timeline` | Makine, ekran ve grafik | Murat Kayra Pamukçu |
| `ports`, `tests` | Arayüzler ve kanıt | Mustafa Garip |

Bir hamlenin yolu: klavye, `HumanPlayer`, `ClientSession`, soketten giden `proposal` satırı,
`ServerSession`, `RulesReferee`, durum özeti taşıyan `commit` satırı ve istemcide aynı
`RulesReferee`. Ardından iki tarafta ekran, log ve grafik güncellenir.

### Sorulabilecek sorular

**Neden zamanlayıcı değil de üç tekrar ACK?** Ödev yeniden gönderim zaman aşımını yasaklar. Üç
tekrar, bir parça eksikken sonraki verinin gelmeyi sürdürdüğünü gösterir (TCP fast retransmit).

**ack neden yalnız parça sonlarında durur?** Alıcı bir parçayı ya bütün alır ya hiç almaz.

**Kayıp taklidi yapınca pencere neden küçülemez?** Kabul etmediğin veri tamponuna girmedi.

**İki program aynı skoru nasıl gösterir?** Olayları yalnız sunucu sıralar. İkisi de olayları aynı
hakeme (referee) uygular; her commit durumun SHA-256 özetini taşır ve istemci karşılaştırır.

**Durum neden saklanmıyor, hep hesaplanıyor?** Paket iptali o zaman daha kısa bir geçmiş
kullanmaktan ibaret olur; geri alınacak başka bir şey kalmaz.

**Soket TCP mi?** Evet. Oyunun `seq` ve `ack` değerleri, gerçek bir TCP bağlantısı üzerinde JSON
satırlarıyla taşınan bir benzetimdir.

## 10. Sorun çıkarsa

| Gördüğün | Yap |
| --- | --- |
| `Error: cannot listen on ...` | Port dolu: iki komuta da `--port 5001` ekle |
| `Error: cannot connect to ...` | Önce sunucuyu başlat, `--host` ve `--port` değerlerine bak |
| `It is not your turn; the line was ignored.` | `Your move` yazısını bekle |
| `Stopped: the other program closed the connection` | Karşı taraf kapandı; ikisini yeniden başlat |
| `--show-graph` pencere açmıyor | Grafik yine `out/` altına kaydedilir |

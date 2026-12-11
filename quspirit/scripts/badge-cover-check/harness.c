// 主机端桩：用真实固件 cover_transfer.c + cover_jpeg.c(tjpgd) 处理浏览器发来的 BLE 写入
#include "cover_transfer.h"
#include "cover_jpeg.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static uint8_t flash[2 * COVER_BANK_BYTES];
static bool rd(void *c, uint32_t o, void *d, size_t n) { (void)c; memcpy(d, flash + o, n); return true; }
static bool wr(void *c, uint32_t o, const void *d, size_t n) { (void)c; for (size_t i = 0; i < n; i++) flash[o + i] &= ((const uint8_t *)d)[i]; return true; }
static bool er(void *c, uint32_t o, size_t n) { (void)c; memset(flash + o, 0xff, n); return true; }
static bool val(const uint8_t *d, size_t n) { return cover_jpeg_decode(d, n, NULL); }
static uint64_t t = 0;
int main(void) {
  memset(flash, 0xff, sizeof flash);
  cover_transfer_t s;
  cover_transfer_init(&s, (cover_io_t){.read = rd, .write = wr, .erase = er, .validate = val});
  char line[1024]; uint8_t pkt[512];
  setvbuf(stdout, NULL, _IOLBF, 0);
  while (fgets(line, sizeof line, stdin)) {
    t += 5;
    if (line[0] == 'W') {
      size_t n = 0; for (char *p = line + 2; p[0] && p[1] && p[0] != '\n'; p += 2) sscanf(p, "%2hhx", &pkt[n++]);
      cover_transfer_packet(&s, pkt, n, t); puts("ok");
    } else if (line[0] == 'R') {
      uint8_t out[24]; cover_transfer_status(&s, out, t);
      for (int i = 0; i < 24; i++) printf("%02x", out[i]); puts("");
    } else if (line[0] == 'D') {
      uint8_t *jpg; size_t n; line[strcspn(line, "\n")] = 0;
      static uint16_t px[360 * 360];
      if (!cover_transfer_copy(&s, &jpg, &n) || !cover_jpeg_decode(jpg, n, px)) { puts("nodecode"); continue; }
      FILE *f = fopen(line + 2, "wb"); fprintf(f, "P6 360 360 255\n");
      for (int i = 0; i < 360 * 360; i++) { uint16_t v = px[i]; fputc((v >> 11) << 3, f); fputc(((v >> 5) & 63) << 2, f); fputc((v & 31) << 3, f); }
      fclose(f); free(jpg); printf("decoded %zu\n", n);
    }
  }
}

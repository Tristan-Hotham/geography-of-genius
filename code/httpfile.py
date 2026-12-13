"""A read-only, seekable file object over HTTP range requests, with a block cache, so that h5py can read a few slices of
a large NetCDF4 file (HYDE 3.3 population counts) without downloading all of it."""
import io
import time
import requests

UA = "geography-of-genius-data-study/2.0 (independent research; python-requests)"


class HTTPFile(io.RawIOBase):
    def __init__(self, url, block=1 << 20):
        self.url, self.block, self.pos, self.cache, self.bytes_read = url, block, 0, {}, 0
        self.s = requests.Session()
        self.s.headers["User-Agent"] = UA
        r = self.s.head(url, allow_redirects=True, timeout=120)
        self.url = r.url
        self.size = int(r.headers["Content-Length"])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos

    def _blk(self, i):
        if i not in self.cache:
            a = i * self.block
            b = min(self.size, a + self.block) - 1
            for k in range(6):
                try:
                    r = self.s.get(self.url, headers={"Range": "bytes=%d-%d" % (a, b)}, timeout=300)
                    r.raise_for_status()
                    break
                except Exception:
                    if k == 5:
                        raise
                    time.sleep(3 * (k + 1))
            self.cache[i] = r.content
            self.bytes_read += len(r.content)
            if len(self.cache) > 400:
                self.cache.pop(next(iter(self.cache)))
        return self.cache[i]

    def readinto(self, b):
        n = min(len(b), self.size - self.pos)
        out, p = bytearray(), self.pos
        while len(out) < n:
            i = p // self.block
            d = self._blk(i)[p - i * self.block:]
            d = d[:n - len(out)]
            out += d
            p += len(d)
        b[:n] = out
        self.pos = p
        return n

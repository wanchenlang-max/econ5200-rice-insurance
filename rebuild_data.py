"""Optional re-extraction. Run with rdatasets 0.2.10 and pandas 2.2.3."""
import hashlib
from pathlib import Path
import pandas as pd
import rdatasets as rd

def extract():
    raw = rd.data('causaldata', 'social_insure')
    assert raw.rownames.is_unique and len(raw) == 1410
    data = raw.drop(columns='rownames').copy()
    # The village codes are sufficient for inference. Retain no place names.
    for col, prefix in [('address', 'N'), ('village', 'A')]:
        codes = pd.factorize(data[col], sort=True)[0]
        assert min(codes) == 0
        data[col] = [f'{prefix}{n+1:03d}' for n in codes]
    return data.to_csv(index=False, float_format='%.12g', lineterminator='\n').encode()

if __name__ == '__main__':
    path = Path(__file__).with_name('social_insure.csv')
    payload = extract()
    if path.exists() and path.read_bytes().replace(b'\r\n',b'\n') != payload:
        raise ValueError('Archive differs. Compare versions before replacing the existing CSV.')
    if not path.exists():
        path.write_bytes(payload)
    print('Verified SHA-256', hashlib.sha256(payload).hexdigest())

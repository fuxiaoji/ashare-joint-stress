"""Build the three daily input fields used by daily_signal.py from a daily archive."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from extract_months import PATTERN


def make_cache(source, output):
    output.mkdir(parents=True, exist_ok=True)
    columns = ['交易日', '收盘价', '成交量（手）', '复权因子']
    with ZipFile(source) as archive:
        for name in sorted(archive.namelist()):
            if not PATTERN.fullmatch(Path(name).name):
                continue
            for encoding in ('utf-8-sig', 'gb18030'):
                try:
                    with archive.open(name) as file:
                        table = pd.read_csv(file, encoding=encoding, usecols=columns)
                    break
                except UnicodeDecodeError:
                    if encoding == 'gb18030':
                        raise
            table = table[columns].apply(pd.to_numeric, errors='coerce')
            table = table.dropna(subset=['交易日']).sort_values('交易日', kind='stable')
            values = np.full((len(table), 8), np.nan, dtype=np.float64)
            values[:, [3, 5, 7]] = table[columns[1:]].to_numpy()
            np.savez_compressed(output / (Path(name).stem + '.npz'),
                                dates=table['交易日'].to_numpy(dtype=np.int32), values=values)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    make_cache(args.source, args.output)

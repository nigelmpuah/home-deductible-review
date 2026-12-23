"""Read the saved workbook without Excel and reconcile its cached numbers."""
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import pandas as pd
import numpy as np


def check(path, folder):
    opt = pd.read_csv(folder / 'options.csv')
    sen = pd.read_csv(folder / 'sensitivity.csv')
    with ZipFile(path) as z:
        assert not any('externalLinks' in s or 'vbaProject' in s for s in z.namelist())
        tabs = [s.get('name') for s in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')]
        assert tabs == ['Summary', 'Customer', 'Sensitivities', 'Inputs', 'PolicyResults']
        values = {}
        for i, tab in enumerate(tabs, 1):
            body = ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml'))
            cells = body.findall('.//{*}c')
            assert all(c.get('t') != 'e' for c in cells)
            if tab == 'PolicyResults':
                assert sum(c.get('r').startswith('B') and int(c.get('r')[1:]) >= 6
                           and c.find('{*}v') is not None for c in cells) == 30000
            else:
                values[tab] = {c.get('r'): c.findtext('{*}v') for c in cells}
        assert float(values['Inputs']['E20']) == opt.seed.iloc[0]
        assert values['Inputs']['F15'] == 'Complete'

    def compare(tab, row, cols, expected):
        got = [float(values[tab][c+str(row)]) for c in cols]
        np.testing.assert_allclose(got, expected, rtol=1e-10, atol=1e-7, err_msg=f'{tab} row {row}')

    for i, o in enumerate(opt[opt.group == 'All'].itertuples(), 26):
        compare('Summary', i, 'BCDEFGHIJ', [o.deductible,o.policies,o.premium,o.paid,
                                           o.expenses,o.profit,o.loss_ratio,o.margin,o.combined_ratio])
    for i, o in enumerate(opt[opt.group != 'All'].itertuples(), 7):
        compare('Summary', i+10, 'DEGHI', [o.offered,o.required,o.combined_ratio,o.paid_mean,o.ler])
        for tag, j in [('',i), ('claimant_',i+10)]:
            compare('Customer', j, 'DFGHI', [o.offered] + [getattr(o,tag+k) for k in
                    ('mean_cost','p95_cost','over_reserve','over_large')])
    for i, o in enumerate(sen.itertuples(), 7):
        compare('Sensitivities', i, 'DEFGHIJ', [o.deductible,o.margin,o.margin_p05,o.margin_p95,
                                                 o.share_below_target,o.required,o.offered])
    print('PASS: 5 sheets, 30,000 rows, 3 portfolio totals, 6 pricing rows, 12 customer rows, 27 sensitivity rows')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))

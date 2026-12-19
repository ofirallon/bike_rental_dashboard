import os
from pathlib import Path
import sys

# Same single-thread setting as train_evaluate.py, applied before numpy is imported.
for _name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_name, '1')

import joblib
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


@pytest.fixture(scope='session')
def fitted(tmp_path_factory):
    from data import read_and_audit
    from train_evaluate import run_pipeline, single_thread
    folder=tmp_path_factory.mktemp('reproduced_results')
    with single_thread():
        config=run_pipeline(ROOT/'hour.csv',folder)
    observed,*_=read_and_audit(ROOT/'hour.csv')
    return dict(folder=folder, config=config, bundle=joblib.load(folder/'artifacts/models.joblib'),
                observations=observed,predictions=pd.read_csv(folder/'predictions.csv'))

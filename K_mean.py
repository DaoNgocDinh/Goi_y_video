import numpy as np
import matplotlib.pyplot as plt
import json
from sklearn.preprocessing import StandardScaler

with open(r"d:\HocTap\HocMay\CuoiKy\data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

import Encoder
    
genre = Encoder.bb(data)

X = np.array([[v["views"], v["like"], v["dislike"], v["length"]] for v in data], dtype=float)

X = np.hstack((genre * 3.0, X))

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

data_genre = [v["genre"] for v in data]
K = len(np.unique(data_genre))//2

def gan_diem_theo_tam(X, cen):
    clusters = []
    for x in X:
        dis = np.linalg.norm(x - cen, axis=1)
        cluster = np.argmin(dis)
        clusters.append(cluster)
    return np.array(clusters)

def update_tam_cum(X, clu, K):
    new_cens = []
    for k in range(K):
        clu_point = X[clu == k]
        new_cen = clu_point.mean(axis=0)
        new_cens.append(new_cen)
    return np.array(new_cens)

def K_means (X, K, max_iters = 1000, tol = 1e-4):
    np.random.seed(42)
    cens = X[np.random.choice(X.shape[0], K, replace=False)]
    for i in range (max_iters):
        clusters = gan_diem_theo_tam(X,cens)
        new_cens = update_tam_cum(X, clusters, K)
        if np.all(np.abs(new_cens - cens) < tol):
            break
        cens = new_cens
    return cens, clusters

ans_cen, ans_clu = K_means (X_scaled, K)

if __name__ == "__main__":
    print (X_scaled)
    for i, x in enumerate(ans_cen):
        print (f"Cum {i} co toa do: {x[0]:.4f}, {x[1]:.4f}, {x[2]:.4f}, {x[3]:.4f}, {x[4]:.4f}")

    for k in range(K):
        idx = np.where(ans_clu == k)[0]
        if len(idx) == 0:
            print (f"Cum {k} khong chua diem nao")
        else:
            print (f"Cum {k} chua :")
            cnt = 0
            for i in idx:
                v = data[i]
                print (f"   {cnt}: {v["name"]} | {v["genre"]} | {v["views"]} | {v['video_id']}")
                cnt=cnt+1

def get_ans ():
    return ans_cen, ans_clu
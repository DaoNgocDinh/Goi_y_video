import numpy as np
import json
import random

from sklearn.preprocessing import StandardScaler

with open(r"d:\HocTap\HocMay\CuoiKy\testT\data.json", "r", encoding="utf-8") as f:
    data = json.load(f)
import hash

genre = hash.bb(data)

X = np.array([[v["views"], v["like"], v["dislike"], v["length"]] for v in data], dtype=float)

X = np.hstack((genre * 3.0, X))

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

K = 20
cen = X_scaled[np.random.choice(X_scaled.shape[0], K, replace=False)]


def gan_diem_theo_tam(X, cen):
    clusters = []
    for x in X:
        dis = np.linalg.norm(x - cen, axis=1)  # tính khoảng cách từ điểm đó đến các tâm
        cluster = np.argmin(dis)  # lấy chỉ số cách tâm nhỏ nhất
        clusters.append(cluster)
    return np.array(clusters)


def update_tam_cum(X, clu, K):
    new_cens = []
    for k in range(K):
        clu_point = X[clu == k]
        new_cen = clu_point.mean(axis=0)
        new_cens.append(new_cen)
    return np.array(new_cens)


def K_means(X, K, max_iters=1000, tol=1e-4):
    cens = X[np.random.choice(X.shape[0], K, replace=False)]
    for i in range(max_iters):
        clusters = gan_diem_theo_tam(X, cens)
        new_cens = update_tam_cum(X, clusters, K)
        if np.all(np.abs(new_cens - cens) < tol):
            break
        cens = new_cens
    return cens, clusters


ans_cen, ans_clu = K_means(X_scaled, K)

# for i, x in enumerate(ans_cen):
    # print(f"Cum {i} co toa do: {x[0]:.2f}, {x[1]:.2f}, {x[2]:.2f}, {x[3]:.2f}, {x[4]:.2f}")

for k in range(K):
    idx = np.where(ans_clu == k)[0]
    if len(idx) == 0:
        print(f"Cum {k} khong chua diem nao")
    else:
        print(f"Cum {k} chua :")
        cnt = 0
        for i in idx:
            v = data[i]
            print(f"   {cnt}: {v['name']} | {v['genre']}")
            cnt += 1


def get_ans():
    return ans_cen, ans_clu

#similarity
def cosine_similarity(vec1, vec2): #đo độ tương đồng giữa 2 vector
    tichvohuong = np.dot(vec1, vec2) #tích vô hướng 2 vector
    dodai = np.linalg.norm(vec1) * np.linalg.norm(vec2)
    return tichvohuong / dodai if dodai != 0 else 0


def recommend(chi_so_video, so_luong_tuong_dong=7, so_luong_da_dang=4):

    vector_hien_tai = X_scaled[chi_so_video]
    cum_hien_tai = ans_clu[chi_so_video]

    danh_sach_tuong_dong = []
    for i in range(len(X_scaled)):
        if i != chi_so_video:
            sim = cosine_similarity(vector_hien_tai, X_scaled[i])
            danh_sach_tuong_dong.append((i, sim))
    # Sắp xếp giảm dần theo độ tương đồng
    danh_sach_tuong_dong.sort(key=lambda x: x[1], reverse=True)
    top_tuong_dong = danh_sach_tuong_dong[:so_luong_tuong_dong]

    # Lấy video ngẫu nhiên từ các cụm khác để đa dạng
    cum_khac = list(set(ans_clu) - {cum_hien_tai})
    video_da_dang = []
    for cum in cum_khac:
        chi_so_cum = np.where(ans_clu == cum)[0]
        if len(chi_so_cum) > 0:
            video_chon = random.sample(list(chi_so_cum), 1)[0]
            video_da_dang.append(video_chon)
        if len(video_da_dang) >= so_luong_da_dang:
            break

    chi_so_goi_y = [i for i, _ in top_tuong_dong] + video_da_dang
    ket_qua = [data[i]["name"] for i in chi_so_goi_y]
    return ket_qua

def hien_thi_tuong_dong(video_index):

    vector_test = X_scaled[video_index]
    cum_test = ans_clu[video_index]

    print(f"\n🎬 Video test: {data[video_index]['name']} (Cụm {cum_test})\n")

    for k in range(K):
        chi_so_cum = np.where(ans_clu == k)[0]
        print(f"--- Cụm {k} ({len(chi_so_cum)} video) ---")

        for i in chi_so_cum:
            loai = "TEST" if i == video_index else "TRAIN"
            sim = cosine_similarity(vector_test, X_scaled[i])
            print(f"[{loai}] {data[i]['name']:<30} | Độ tương đồng: {sim:.3f}")
        print()

hien_thi_tuong_dong(10)


# print(recommend(10))

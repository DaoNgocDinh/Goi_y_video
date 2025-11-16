from Similarity import Cos, get_similarity
from K_mean import X_scaled, ans_clu, data, K, ans_cen
import numpy as np
import random
import json
import os

USER_FILE = "user_data.json"
tat_ca_goi_y = []

def load_user_data(default_vector):
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if data.get("user_vector"):
                return np.array(data["user_vector"], dtype=float)
    return np.copy(default_vector)

def save_user_data (user_vector):
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump({"user_vector": user_vector.tolist()}, f, ensure_ascii=False, indent=2)

default_vector = np.copy(ans_cen[random.randint(0, K - 1)])
user_vector = load_user_data(default_vector)

print (user_vector)

def reset_user():
    global user_vector

    if os.path.exists(USER_FILE):
        os.remove(USER_FILE)
        print("🧹 Đã xóa dữ liệu người dùng!")

    user_vector = np.copy(ans_cen[random.randint(0, K - 1)])
    print("🎯 Đã reset vector người dùng:", np.round(user_vector, 3))

def do_bao_phu(danh_sach_goi_y):
    tong_so_video = len(data)
    so_luong_khac_nhau = len(set(danh_sach_goi_y))
    return so_luong_khac_nhau / tong_so_video


def do_da_dang(danh_sach_goi_y):
    if len(danh_sach_goi_y) < 2:
        return 0

    chi_so_list = [next(i for i, v in enumerate(data) if v['video_id'] == vid)
                   for vid in danh_sach_goi_y]

    ds_sim = []
    for i in range(len(chi_so_list)):
        for j in range(i + 1, len(chi_so_list)):
            ds_sim.append(Cos(X_scaled[chi_so_list[i]], X_scaled[chi_so_list[j]]))

    trung_binh_sim = np.mean(ds_sim)
    return 1 - trung_binh_sim

def recommend(chi_so_video, so_luong_cung_cum = 2, so_luong_tuong_dong=10, so_luong_da_dang=8):

    global user_vector

    if isinstance(chi_so_video, str):
        chi_so_video = next((i for i, v in enumerate(data) if v["video_id"] == chi_so_video), None)
        if chi_so_video is None:
            print("⚠️ Không tìm thấy video_id trong data")
            return []

    dis_user = np.linalg.norm(ans_cen - user_vector, axis = 1)
    cum_nguoi_dung = np.argmin(dis_user)

    cum_video_duoc_chon = ans_clu[chi_so_video]

    cum_hien_tai = cum_nguoi_dung

    idx_cung_cum = np.where(ans_clu == cum_hien_tai)[0]

    print(f"\n🎯 Video gốc: {data[chi_so_video]['name']} (Cụm {cum_video_duoc_chon})")
    print(f"📦 Cụm {cum_hien_tai} có {len(idx_cung_cum)} video:")
    print([data[i]["name"] for i in idx_cung_cum])

    danh_sach_tuong_dong = []
    for i in idx_cung_cum:
        if i != chi_so_video:
            sim = Cos(user_vector, X_scaled[i])
            danh_sach_tuong_dong.append((i, sim))

    danh_sach_tuong_dong.sort(key=lambda x: x[1], reverse=True)
    top_tuong_dong = danh_sach_tuong_dong[:so_luong_tuong_dong]

    simis = get_similarity()
    simi = simis[cum_hien_tai].copy()
    simi[cum_hien_tai] = -1
    top_cum_khac = np.argsort(simi)[-4:]
    cum_khac = top_cum_khac.tolist()

    tong_hop_video_da_dang = []
    for cum in cum_khac:
        chi_so_cum = np.where(ans_clu == cum)[0]
        tong_hop_video_da_dang.extend(chi_so_cum.tolist())

    chi_so_cum = np.where(ans_clu == cum)[0]
    if len(tong_hop_video_da_dang) > 0:
        video_da_dang = random.sample(
        tong_hop_video_da_dang,
        min(so_luong_da_dang, len(tong_hop_video_da_dang))
    )
    else:
        video_da_dang = []

    idx_cung_cum_video = np.where(ans_clu == cum_video_duoc_chon)[0]
    video_cung_cum_video = [i for i in idx_cung_cum_video if i != chi_so_video]

    if len(video_cung_cum_video) > 0:
        video_cung_cum_video = random.sample(
            video_cung_cum_video,
            min(so_luong_cung_cum, len(video_cung_cum_video))
        )
    else:
        video_cung_cum_video = []

    chi_so_goi_y = video_cung_cum_video + [i for i, _ in top_tuong_dong] + video_da_dang
    chi_so_goi_y = list(dict.fromkeys(int(i) for i in chi_so_goi_y))
    
    ket_qua = [data[i]["video_id"] for i in chi_so_goi_y]

    print("\n💡 Video cùng cụm với video chọn:")
    for i in video_cung_cum_video:
        print(f" - {data[i]['name']} (Cụm {ans_clu[i]})")

    print("\n💡 Gợi ý video tương đồng (cùng cụm):")
    for i, sim in top_tuong_dong:
        print(f" - {data[i]['name']} | Độ tương đồng: {sim:.3f}")

    print("\n🌍 Gợi ý video đa dạng (khác cụm):")
    for i in video_da_dang:
        print(f" - {data[i]['name']} (Cụm {ans_clu[i]})")

    alpha = 0.3
    user_vector = (1 - alpha) * user_vector + alpha * X_scaled[chi_so_video]

    print("📍 Tọa độ người dùng hiện tại:", np.round(user_vector, 3))

    save_user_data(user_vector)

    cov = do_bao_phu(ket_qua)
    div = do_da_dang(ket_qua)
    
    print(f"\n📊 Độ bao phủ: {cov:.3f}, Độ đa dạng: {div:.3f}")

    tat_ca_goi_y.extend(ket_qua)
    cov = do_bao_phu(ket_qua)
    div = do_da_dang(ket_qua)

    print(f"\n video:{[data[i]["name"] for i in chi_so_goi_y]}")
    print(f"\n video dang xem:{data[chi_so_video]["name"] }")
    print(f"\n Độ bao phủ: {cov:.3f}, Độ đa dạng: {div:.3f}")
    cov_all = do_bao_phu(tat_ca_goi_y)
    div_all = do_da_dang(tat_ca_goi_y)
    print(f"Tổng thể sau nhiều lượt — Bao phủ: {cov_all:.3f}, Đa dạng: {div_all:.3f}")
    return ket_qua


def recommend_for_user(so_luong_tuong_dong=10, so_luong_da_dang=8):
    global user_vector

    dis_user = np.linalg.norm(ans_cen - user_vector, axis=1)
    cum_nguoi_dung = np.argmin(dis_user)

    idx_cung_cum = np.where(ans_clu == cum_nguoi_dung)[0]

    danh_sach_tuong_dong = []
    for i in idx_cung_cum:
        sim = Cos(user_vector, X_scaled[i])
        danh_sach_tuong_dong.append((i, sim))

    danh_sach_tuong_dong.sort(key=lambda x: x[1], reverse=True)
    top_tuong_dong = danh_sach_tuong_dong[:so_luong_tuong_dong]

    simis = get_similarity()
    simi = simis[cum_nguoi_dung].copy()
    simi[cum_nguoi_dung] = -1
    top_cum_khac = np.argsort(simi)[-4:]
    cum_khac = top_cum_khac.tolist()

    video_da_dang = []
    for cum in cum_khac:
        chi_so_cum = np.where(ans_clu == cum)[0]
        if len(chi_so_cum) > 0:
            video_chon = random.choice(chi_so_cum)
            video_da_dang.append(video_chon)
        if len(video_da_dang) >= so_luong_da_dang:
            break

    chi_so_goi_y = [i for i, _ in top_tuong_dong] + video_da_dang
    ket_qua = [data[i]["video_id"] for i in chi_so_goi_y]

    print(f"\n📍 User hiện tại ở cụm {cum_nguoi_dung}")
    print(f"💡 Gợi ý video theo hồ sơ người dùng:")
    for i, sim in top_tuong_dong:
        print(f" - {data[i]['name']} | Độ tương đồng: {sim:.3f}")

    return ket_qua
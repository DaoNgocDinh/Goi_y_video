import numpy as np
from K_mean import get_ans

def Cos (a, b):
    ans = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))   
    return (ans+1) /2 

def tinh_similarity(cens, mode="cosine"):
    K = len(cens)
    sim = np.zeros((K, K))

    for i in range(K):
        for j in range(K):
            if i == j:
                sim[i, j] = 1.0
            else:
                if mode == "cosine":
                    a = cens[i]
                    b = cens[j]
                    sim[i, j] = Cos(a,b)
                elif mode == "euclidean":
                    dis = np.linalg.norm(cens[i] - cens[j])
                    sim[i, j] = 1 / (1 + dis)
                else:
                    raise ValueError("Mode phải là 'cosine' hoặc 'euclidean'")
    return sim

# pairs = []

ans_cen, ans_clu = get_ans()

# mode = "cosine"
# sim = tinh_similarity(ans_cen, mode)

# K = len(ans_cen)
# for i in range(K):
#     for j in range(i + 1, K):
#         pairs.append(((i, j), sim[i, j]))
# pairs.sort(key=lambda x: x[1], reverse=True)
mode = "cosine"
sim = tinh_similarity(ans_cen, mode)

def get_similarity():
    return sim

if __name__ == "__main__":
    print(f"\n=== Ma trận độ tương đồng giữa các cụm ({mode}) ===")
    np.set_printoptions(precision=3, suppress=True)
    print(sim)
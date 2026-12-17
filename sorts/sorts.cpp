// Роль 0: сортировки. Каждая сортировка работает с массивом через Recorder,
// который пишет в текстовый лог каждую операцию:
//   N <n>                - размер
//   init a0 a1 ... an-1  - исходный массив
//   c i j                - сравнение a[i] и a[j]
//   s i j                - обмен a[i] и a[j]
//   w i v                - запись a[i] = v
// По такому логу можно восстановить состояние массива на любой итерации.
//
// ./sorts <algorithm> <n> <seed> <out.txt>
// algorithm: bubble insertion selection shell merge quick heap
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <string>
#include <vector>

struct Recorder {
    std::vector<int> a;
    std::ofstream out;
    Recorder(std::vector<int> v, const std::string& name) : a(std::move(v)), out(name) {
        out << "N " << a.size() << "\ninit";
        for (int x : a) out << ' ' << x;
        out << '\n';
    }
    bool less(int i, int j) { out << "c " << i << ' ' << j << '\n'; return a[i] < a[j]; }
    void swap(int i, int j) { out << "s " << i << ' ' << j << '\n'; std::swap(a[i], a[j]); }
    void write(int i, int v) { out << "w " << i << ' ' << v << '\n'; a[i] = v; }
    int size() const { return int(a.size()); }
};

void bubble(Recorder& r) {
    for (int n = r.size(); n > 1; n--) {
        bool swapped = false;
        for (int i = 0; i + 1 < n; i++)
            if (r.less(i + 1, i)) { r.swap(i, i + 1); swapped = true; }
        if (!swapped) break;
    }
}

void insertion(Recorder& r) {
    for (int i = 1; i < r.size(); i++)
        for (int j = i; j > 0 && r.less(j, j - 1); j--) r.swap(j, j - 1);
}

void selection(Recorder& r) {
    for (int i = 0; i < r.size() - 1; i++) {
        int m = i;
        for (int j = i + 1; j < r.size(); j++) if (r.less(j, m)) m = j;
        if (m != i) r.swap(i, m);
    }
}

void shell(Recorder& r) {
    for (int gap = r.size() / 2; gap > 0; gap /= 2)
        for (int i = gap; i < r.size(); i++)
            for (int j = i; j >= gap && r.less(j, j - gap); j -= gap) r.swap(j, j - gap);
}

void merge_rec(Recorder& r, int lo, int hi) {            // [lo, hi)
    if (hi - lo < 2) return;
    int mid = (lo + hi) / 2;
    merge_rec(r, lo, mid);
    merge_rec(r, mid, hi);
    std::vector<int> tmp;
    int i = lo, j = mid;
    while (i < mid && j < hi) tmp.push_back(r.less(j, i) ? r.a[j++] : r.a[i++]);
    while (i < mid) tmp.push_back(r.a[i++]);
    while (j < hi) tmp.push_back(r.a[j++]);
    for (int k = 0; k < int(tmp.size()); k++) r.write(lo + k, tmp[k]);
}
void merge(Recorder& r) { merge_rec(r, 0, r.size()); }

void quick_rec(Recorder& r, int lo, int hi) {            // [lo, hi], схема Ломуто, опорный - середина
    if (lo >= hi) return;
    r.swap((lo + hi) / 2, hi);
    int p = lo;
    for (int i = lo; i < hi; i++)
        if (r.less(i, hi)) { if (i != p) r.swap(i, p); p++; }
    r.swap(p, hi);
    quick_rec(r, lo, p - 1);
    quick_rec(r, p + 1, hi);
}
void quick(Recorder& r) { quick_rec(r, 0, r.size() - 1); }

void sift(Recorder& r, int i, int n) {
    while (true) {
        int m = i, L = 2 * i + 1, R = 2 * i + 2;
        if (L < n && r.less(m, L)) m = L;
        if (R < n && r.less(m, R)) m = R;
        if (m == i) return;
        r.swap(i, m); i = m;
    }
}
void heap(Recorder& r) {
    for (int i = r.size() / 2 - 1; i >= 0; i--) sift(r, i, r.size());
    for (int n = r.size() - 1; n > 0; n--) { r.swap(0, n); sift(r, 0, n); }
}

int main(int argc, char* argv[]) {
    std::map<std::string, std::function<void(Recorder&)>> algo = {
        {"bubble", bubble}, {"insertion", insertion}, {"selection", selection},
        {"shell", shell}, {"merge", merge}, {"quick", quick}, {"heap", heap}};
    if (argc < 5 || !algo.count(argv[1])) {
        std::cerr << "usage: " << argv[0] << " <bubble|insertion|selection|shell|merge|quick|heap> n seed out.txt\n";
        return 1;
    }
    int n = std::atoi(argv[2]);
    std::vector<int> v(n);
    std::iota(v.begin(), v.end(), 1);                  // значения 1..n, перемешанные
    std::mt19937 rng(std::atoi(argv[3]));
    std::shuffle(v.begin(), v.end(), rng);
    Recorder r(v, argv[4]);
    algo[argv[1]](r);
    if (!std::is_sorted(r.a.begin(), r.a.end())) { std::cerr << argv[1] << ": NOT SORTED\n"; return 2; }
    return 0;
}

// Lời giải tham chiếu viết từ đề bài (cấp ĐỀ, không xem bài làm sinh viên).
#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
struct Date { int day, month, year; string era; };
struct General { string name, nationality; Date born, death; vector<string> known_battles; };
struct Node { General general; Node* left; Node* right; };
Date readDate(const string& s) { Date d; char c; stringstream q(s); q >> d.day >> c >> d.month >> c >> d.year >> d.era; return d; }
vector<General> prob1(string filename) {
    vector<General> v; ifstream f(filename.c_str()); string l; getline(f, l);
    while (getline(f, l)) {
        if (l.empty()) continue;
        stringstream s(l); General g; string b, d, k, x;
        getline(s, g.name, ','); getline(s, g.nationality, ','); getline(s, b, ','); getline(s, d, ','); getline(s, k, ',');
        g.born = readDate(b); g.death = readDate(d); stringstream t(k);
        while (getline(t, x, '|')) g.known_battles.push_back(x);
        v.push_back(g);
    }
    return v;
}
long key(const Date& d) { return (d.era == "BC" ? -d.year : d.year) * 10000L + d.month * 100 + d.day; }
bool before(const General& a, const General& b) { return key(a.born) != key(b.born) ? key(a.born) < key(b.born) : key(a.death) < key(b.death); }
Node* prob2(vector<General> v) {
    Node* r = NULL;
    for (size_t i = 0; i < v.size(); i++) {
        Node** q = &r; while (*q) q = before(v[i], (*q)->general) ? &(*q)->left : &(*q)->right;
        *q = new Node; (*q)->general = v[i]; (*q)->left = (*q)->right = NULL;
    }
    return r;
}
int prob3(Node* r, string y) {
    if (!r) return 0; stringstream s; s << r->general.born.year << " " << r->general.born.era;
    return (s.str() == y) + prob3(r->left, y) + prob3(r->right, y);
}
void prob4(Node*& r, string b) {
    if (!r) return; prob4(r->left, b); prob4(r->right, b);
    for (size_t i = 0; i < r->general.known_battles.size(); i++) if (r->general.known_battles[i] == b) return;
    if (!r->left) { r = r->right; return; }
    if (!r->right) { r = r->left; return; }
    Node** q = &r->right; while ((*q)->left) q = &(*q)->left;
    r->general = (*q)->general; *q = (*q)->right;
}

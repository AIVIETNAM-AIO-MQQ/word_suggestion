import streamlit as st

def load_vocab(file_path):
    """Đọc file từ vựng, chuẩn hóa và trả về list đã sắp xếp."""
    with open(file_path, 'r') as f:
        lines = f.readlines()
    words = sorted({line.strip().lower() for line in lines if line.strip()})
    return words

def levenshtein_distance(token_1, token_2):
    # Gọi distances[i][j] là khoảng cách giữa i ký tự đầu tiên của token_1 và j ký tự đầu tiên của token_2
    distances = [[0] * (len(token_2) + 1) for i in range(len(token_1) + 1)]
    # Khoảng cách giữa i ký tự đầu tiên của token_1 và 0 ký tự đầu tiên của token_2
    for i in range(len(token_1) + 1):
        distances[i][0] = i
    #Tương tự như trên
    for j in range(len(token_2) + 1):
        distances[0][j] = j
    for i in range(1, len(token_1) + 1):
        for j in range(1, len(token_2) + 1):
            #Nếu token_1[i] == token2[j] thì khoảng cách giữa i ký tự đầu tiên của token_1 và j ký tự đầu token_2 bằng khoảng cách của (i-1, j-1) ký tự đầu tương ứng
            if token_1[i - 1] == token_2[j - 1]: 
                distances[i][j] = distances[i - 1][j - 1]
            else:
                # Quy ước: distances[i][j - 1] là chèn ký tự thứ j của token_2 vào token_1, khoảng cách sẽ là 1 + distances[i][j - 1]
                #          distances[i - 1][j] là xoá ký tự thứ i của token_1, khoảng cách là 1 + distances[i + 1][j]
                #          distances[i - 1][j - 1] là thay thế ký tự thứ i của token_1 bằng ký tự thứ j của token_2, khoảng cách là 1 + distances[i - 1][j - 1]
                #          Lấy min khoảng cách của 3 phép tính trên, ta sẽ tìm được cách tối ưu hoá distances
                distances[i][j] = 1 + min(distances[i][j - 1], distances[i - 1][j], distances[i - 1][j - 1])
    return distances[len(token_1)][len(token_2)]

def suggest_corrections(word, vocab):
    """Trả về top_3 từ gần nhất dựa trên Levenshtein."""
    if not word or not vocab:
        return []
    # Đưa về từ viết thường để trả kết quả tốt nhất do máy tính phân biệt hoa và thường
    word = word.lower()
    candidates = []
    for v in vocab:
        # Nếu độ dài từ cần tìm và độ dài của v chênh nhau nhiều hơn 4 thì đây ít có khả năng là từ đúng nên bỏ qua
        if abs(len(word) - len(v)) <= 4:
            dist = levenshtein_distance(word, v)
            candidates.append((v, dist))
    #Sort theo khoảng cách để tìm ra những từ tối ưu thay thế
    candidates.sort(key=lambda x: x[1])
    #Đưa ra top 3 từ đúng nhất
    return candidates[:3]

def main():
    vocabs = load_vocab('source/data/vocab.txt')
    if not vocabs:
        st.stop()

    st.title("Sửa lỗi chính tả với Levenshtein Distance")
    st.markdown("Nhập từ cần kiểm tra, hệ thống sẽ đề xuất từ gần đúng nhất trong từ điển.")

    word = st.text_input("Từ cần sửa:", placeholder="Ví dụ: aplle, compter, studnt...")

    if st.button("Sửa lỗi"):
        if not word:
            st.info("Vui lòng nhập từ cần sửa.")
            return

        with st.spinner("Đang xử lý..."):
            suggestions = suggest_corrections(word.strip(), vocabs)

        if suggestions:
            best_word, best_dist = suggestions[0]
            st.success(f"**Gợi ý tốt nhất:** {best_word} (khoảng cách = {best_dist})")

            if len(suggestions) > 1:
                st.subheader("Các gợi ý khác:")
                data = {
                    "Từ trong từ điển": [w for w, _ in suggestions[1:]],
                    "Khoảng cách": [d for _, d in suggestions[1:]]
                }
                st.dataframe(data, use_container_width=True)
        else:
            st.warning("Không tìm thấy từ gợi ý nào phù hợp. Hãy thử từ khác.")

        with st.expander("Xem toàn bộ từ điển"):
            st.write(vocabs)

if __name__ == "__main__":
    main()
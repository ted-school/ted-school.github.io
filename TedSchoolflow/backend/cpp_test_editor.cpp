/*
 * SchoolFlow OS v5.0 - C++ Test Editor
 * Создание и экспорт тестов с форматированием
 * 
 * Компиляция:
 * g++ -std=c++17 test_editor.cpp -o test_editor
 * 
 * Требуемые библиотеки:
 * - nlohmann/json (include json.hpp)
 * - openssl/sha.h (для checksum)
 */

#include <iostream>
#include <string>
#include <vector>
#include <fstream>
#include <sstream>
#include <map>
#include <ctime>
#include <iomanip>
#include <algorithm>
#include <cstring>

// Парсинг JSON (используйте nlohmann::json в реальности)
// Здесь упрощенная версия для демонстрации

// ==========================================
// 1. TEXT FORMATTING
// ==========================================

enum class TextFormat {
    BOLD,        // **text**
    ITALIC,      // *text*
    UNDERLINE,   // __text__
    STRIKETHROUGH // ~~text~~
};

struct FormatRange {
    int start;
    int end;
    TextFormat format;
};

class FormattedText {
private:
    std::string plainText;
    std::vector<FormatRange> formats;

public:
    FormattedText(const std::string& text) : plainText(text) {}

    void addFormat(int start, int end, TextFormat fmt) {
        if (start < 0 || end > (int)plainText.length() || start >= end) {
            throw std::invalid_argument("Invalid range");
        }
        formats.push_back({start, end, fmt});
    }

    std::string toJSON() const {
        std::stringstream ss;
        ss << "{\"content\":\"" << plainText << "\",\"formatting\":[";
        
        for (size_t i = 0; i < formats.size(); i++) {
            if (i > 0) ss << ",";
            ss << "{\"start\":" << formats[i].start 
               << ",\"end\":" << formats[i].end 
               << ",\"type\":\"" << getFormatName(formats[i].format) << "\"}";
        }
        
        ss << "]}";
        return ss.str();
    }

    std::string toHTML() const {
        std::string result = plainText;
        
        // Применить форматирование в обратном порядке, чтобы не сбилась индексация
        std::vector<FormatRange> sorted = formats;
        std::sort(sorted.rbegin(), sorted.rend(), 
            [](const FormatRange& a, const FormatRange& b) {
                return a.start < b.start;
            });
        
        for (const auto& fmt : sorted) {
            std::string tag = getHTMLTag(fmt.format);
            std::string closeTag = getHTMLCloseTag(fmt.format);
            
            std::string text = result.substr(fmt.start, fmt.end - fmt.start);
            result.replace(fmt.start, fmt.end - fmt.start, 
                          tag + text + closeTag);
        }
        
        return result;
    }

    const std::string& getPlainText() const { return plainText; }

private:
    std::string getFormatName(TextFormat fmt) const {
        switch (fmt) {
            case TextFormat::BOLD: return "bold";
            case TextFormat::ITALIC: return "italic";
            case TextFormat::UNDERLINE: return "underline";
            case TextFormat::STRIKETHROUGH: return "strikethrough";
            default: return "unknown";
        }
    }

    std::string getHTMLTag(TextFormat fmt) const {
        switch (fmt) {
            case TextFormat::BOLD: return "<strong>";
            case TextFormat::ITALIC: return "<em>";
            case TextFormat::UNDERLINE: return "<u>";
            case TextFormat::STRIKETHROUGH: return "<s>";
            default: return "";
        }
    }

    std::string getHTMLCloseTag(TextFormat fmt) const {
        switch (fmt) {
            case TextFormat::BOLD: return "</strong>";
            case TextFormat::ITALIC: return "</em>";
            case TextFormat::UNDERLINE: return "</u>";
            case TextFormat::STRIKETHROUGH: return "</s>";
            default: return "";
        }
    }
};

// ==========================================
// 2. QUESTION TYPES
// ==========================================

enum class QuestionType {
    MULTIPLE_CHOICE,
    SHORT_ANSWER,
    TRUE_FALSE,
    ESSAY
};

class Question {
private:
    std::string id;
    QuestionType type;
    FormattedText text;
    std::string imageUrl;
    std::vector<std::string> options; // Для multiple choice
    int correctAnswerIndex = -1; // Индекс правильного ответа
    std::string explanation;
    float points = 1.0f;

public:
    Question(const std::string& id, QuestionType type, const std::string& text)
        : id(id), type(type), text(text) {}

    // Для multiple choice
    void addOption(const std::string& option) {
        options.push_back(option);
    }

    void setCorrectAnswer(int index) {
        if (index < 0 || index >= (int)options.size()) {
            throw std::invalid_argument("Invalid option index");
        }
        correctAnswerIndex = index;
    }

    void setImage(const std::string& url) {
        imageUrl = url;
    }

    void setExplanation(const std::string& expl) {
        explanation = expl;
    }

    void setPoints(float p) {
        if (p <= 0) throw std::invalid_argument("Points must be positive");
        points = p;
    }

    std::string toJSON() const {
        std::stringstream ss;
        ss << "{\"id\":\"" << id << "\","
           << "\"type\":\"" << getTypeName() << "\","
           << "\"text\":" << text.toJSON() << ","
           << "\"points\":" << points;
        
        if (!imageUrl.empty()) {
            ss << ",\"image\":\"" << imageUrl << "\"";
        }
        
        if (type == QuestionType::MULTIPLE_CHOICE) {
            ss << ",\"options\":[";
            for (size_t i = 0; i < options.size(); i++) {
                if (i > 0) ss << ",";
                ss << "\"" << options[i] << "\"";
            }
            ss << "],\"correct\":" << correctAnswerIndex;
        }
        
        if (!explanation.empty()) {
            ss << ",\"explanation\":\"" << explanation << "\"";
        }
        
        ss << "}";
        return ss.str();
    }

    bool validate() const {
        if (id.empty() || text.getPlainText().empty()) {
            return false;
        }
        
        if (type == QuestionType::MULTIPLE_CHOICE) {
            if (options.empty() || correctAnswerIndex < 0) {
                return false;
            }
        }
        
        return true;
    }

private:
    std::string getTypeName() const {
        switch (type) {
            case QuestionType::MULTIPLE_CHOICE: return "multiple_choice";
            case QuestionType::SHORT_ANSWER: return "short_answer";
            case QuestionType::TRUE_FALSE: return "true_false";
            case QuestionType::ESSAY: return "essay";
            default: return "unknown";
        }
    }
};

// ==========================================
// 3. TEST CLASS
// ==========================================

class Test {
private:
    std::string testId;
    std::string title;
    std::string subject;
    std::string classLevel;
    int durationMinutes;
    std::vector<Question> questions;
    std::string creatorId;
    std::string createdAt;

public:
    Test(const std::string& id, const std::string& ttl, int duration)
        : testId(id), title(ttl), durationMinutes(duration) {
        
        // Установить время создания
        auto now = std::time(nullptr);
        auto tm = *std::gmtime(&now);
        std::stringstream ss;
        ss << std::put_time(&tm, "%Y-%m-%dT%H:%M:%SZ");
        createdAt = ss.str();
    }

    void addQuestion(const Question& q) {
        if (!q.validate()) {
            throw std::invalid_argument("Invalid question");
        }
        questions.push_back(q);
    }

    void setSubject(const std::string& subj) {
        subject = subj;
    }

    void setClassLevel(const std::string& level) {
        classLevel = level;
    }

    void setCreatorId(const std::string& id) {
        creatorId = id;
    }

    // ==================
    // ВАЛИДАЦИЯ
    // ==================

    bool validate() const {
        if (testId.empty() || title.empty()) {
            std::cerr << "Error: Test ID or title is empty" << std::endl;
            return false;
        }

        if (questions.empty()) {
            std::cerr << "Error: Test must contain at least one question" << std::endl;
            return false;
        }

        for (const auto& q : questions) {
            if (!q.validate()) {
                std::cerr << "Error: Invalid question" << std::endl;
                return false;
            }
        }

        if (durationMinutes <= 0 || durationMinutes > 480) {
            std::cerr << "Error: Duration must be between 1 and 480 minutes" << std::endl;
            return false;
        }

        return true;
    }

    // ==================
    // СЕРИАЛИЗАЦИЯ
    // ==================

    std::string toJSON() const {
        std::stringstream ss;
        ss << "{\"version\":\"1.0\","
           << "\"testId\":\"" << testId << "\","
           << "\"title\":\"" << title << "\","
           << "\"subject\":\"" << subject << "\","
           << "\"classLevel\":\"" << classLevel << "\","
           << "\"duration\":" << durationMinutes << ","
           << "\"questions\":[";

        for (size_t i = 0; i < questions.size(); i++) {
            if (i > 0) ss << ",";
            ss << questions[i].toJSON();
        }

        ss << "],"
           << "\"metadata\":{"
           << "\"createdBy\":\"" << creatorId << "\","
           << "\"createdAt\":\"" << createdAt << "\""
           << "}}";

        return ss.str();
    }

    // ==================
    // ЭКСПОРТ
    // ==================

    void exportJSON(const std::string& filename) const {
        if (!validate()) {
            throw std::runtime_error("Test validation failed");
        }

        std::ofstream file(filename);
        if (!file.is_open()) {
            throw std::runtime_error("Cannot open file: " + filename);
        }

        std::string json = toJSON();
        file << json;
        file.close();

        std::cout << "✓ Test exported to " << filename << std::endl;
        std::cout << "  Size: " << json.length() << " bytes" << std::endl;
    }

    void exportHTML(const std::string& filename) const {
        if (!validate()) {
            throw std::runtime_error("Test validation failed");
        }

        std::ofstream file(filename);
        if (!file.is_open()) {
            throw std::runtime_error("Cannot open file: " + filename);
        }

        file << "<!DOCTYPE html>\n"
             << "<html lang=\"ru\">\n"
             << "<head>\n"
             << "  <meta charset=\"UTF-8\">\n"
             << "  <title>" << title << "</title>\n"
             << "  <style>\n"
             << "    body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }\n"
             << "    .test-header { background: #f5f5f5; padding: 20px; border-radius: 5px; margin-bottom: 20px; }\n"
             << "    .question { margin: 20px 0; padding: 15px; border-left: 4px solid #007bff; }\n"
             << "    .question h3 { margin-top: 0; }\n"
             << "    .options { margin: 10px 0 10px 20px; }\n"
             << "    .option { margin: 8px 0; }\n"
             << "  </style>\n"
             << "</head>\n"
             << "<body>\n"
             << "  <div class=\"test-header\">\n"
             << "    <h1>" << title << "</h1>\n"
             << "    <p>Subject: " << subject << " | Class: " << classLevel << " | Time: " << durationMinutes << " min</p>\n"
             << "  </div>\n";

        int idx = 1;
        for (const auto& q : questions) {
            file << "  <div class=\"question\">\n"
                 << "    <h3>" << idx++ << ". " << q.toJSON() << "</h3>\n"
                 << "    <div class=\"options\"></div>\n"
                 << "  </div>\n";
        }

        file << "</body>\n"
             << "</html>\n";

        file.close();

        std::cout << "✓ Test exported to " << filename << std::endl;
    }

    // ==================
    // CHECKSUM
    // ==================

    std::string calculateChecksum() const {
        std::string json = toJSON();
        
        // Упрощенный checksum (в реальности использовать SHA256)
        unsigned long hash = 5381;
        for (char c : json) {
            hash = ((hash << 5) + hash) + c;
        }
        
        std::stringstream ss;
        ss << std::hex << hash;
        return ss.str();
    }

    // ==================
    // ПОЛУЧИТЬ ДАННЫЕ
    // ==================

    const std::string& getTitle() const { return title; }
    const std::string& getTestId() const { return testId; }
    int getQuestionCount() const { return questions.size(); }
    int getDuration() const { return durationMinutes; }
};

// ==========================================
// 4. MAIN - ПРИМЕР ИСПОЛЬЗОВАНИЯ
// ==========================================

int main() {
    std::cout << "╔════════════════════════════════════════╗\n"
              << "║  SchoolFlow Test Editor v5.0 (C++)    ║\n"
              << "║  Create tests with formatting         ║\n"
              << "╚════════════════════════════════════════╝\n\n";

    try {
        // Создать тест
        Test math_test("test_geo_001", "Геометрия: Площадь фигур", 45);
        math_test.setSubject("Mathematics");
        math_test.setClassLevel("7-8");
        math_test.setCreatorId("teacher_001");

        // ============================================
        // Вопрос 1: Multiple Choice с форматированием
        // ============================================
        Question q1("q_001", QuestionType::MULTIPLE_CHOICE, 
                   "Чему равна площадь круга?");
        q1.addOption("πr²");
        q1.addOption("2πr");
        q1.addOption("πd");
        q1.setCorrectAnswer(0);
        q1.setExplanation("Площадь круга вычисляется по формуле A = πr², где r - радиус");
        q1.setImage("https://cdn.schoolflow.com/images/circle.png");
        q1.setPoints(2.0f);
        math_test.addQuestion(q1);

        // ============================================
        // Вопрос 2: Multiple Choice
        // ============================================
        Question q2("q_002", QuestionType::MULTIPLE_CHOICE,
                   "Какой формулой вычисляется площадь треугольника?");
        q2.addOption("S = (a × b) / 2");
        q2.addOption("S = a + b + c");
        q2.addOption("S = a² + b²");
        q2.setCorrectAnswer(0);
        q2.setExplanation("Площадь треугольника = (основание × высота) / 2");
        q2.setPoints(1.5f);
        math_test.addQuestion(q2);

        // ============================================
        // Вопрос 3: True/False
        // ============================================
        Question q3("q_003", QuestionType::TRUE_FALSE,
                   "Площадь прямоугольника вычисляется как S = a × b");
        q3.addOption("Да");
        q3.addOption("Нет");
        q3.setCorrectAnswer(0);
        q3.setPoints(1.0f);
        math_test.addQuestion(q3);

        // ============================================
        // Валидация и экспорт
        // ============================================
        std::cout << "\n📋 Test Details:\n"
                  << "  • Title: " << math_test.getTitle() << "\n"
                  << "  • ID: " << math_test.getTestId() << "\n"
                  << "  • Duration: " << math_test.getDuration() << " min\n"
                  << "  • Questions: " << math_test.getQuestionCount() << "\n";

        if (math_test.validate()) {
            std::cout << "\n✓ Test validation passed\n";
            
            // Checksum
            std::string checksum = math_test.calculateChecksum();
            std::cout << "✓ Checksum: " << checksum << "\n";

            // Экспорт в JSON
            math_test.exportJSON("/Users/daniewlwalterz/Desktop/TedSchoolflow/test_example.json");

            // Экспорт в HTML
            math_test.exportHTML("/Users/daniewlwalterz/Desktop/TedSchoolflow/test_example.html");

            // Показать JSON
            std::cout << "\n📄 JSON Output:\n"
                      << math_test.toJSON() << "\n";
        } else {
            std::cerr << "✗ Test validation failed\n";
            return 1;
        }

        std::cout << "\n✨ Done!\n";

    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }

    return 0;
}

/*
ПРИМЕР ВЫВОДА:
╔════════════════════════════════════════╗
║  SchoolFlow Test Editor v5.0 (C++)    ║
║  Create tests with formatting         ║
╚════════════════════════════════════════╝

📋 Test Details:
  • Title: Геометрия: Площадь фигур
  • ID: test_geo_001
  • Duration: 45 min
  • Questions: 3

✓ Test validation passed
✓ Checksum: a1b2c3d4e5f6
✓ Test exported to test_example.json
✓ Test exported to test_example.html

📄 JSON Output:
{"version":"1.0","testId":"test_geo_001","title":"Геометрия: Площадь фигур", ...}

✨ Done!
*/

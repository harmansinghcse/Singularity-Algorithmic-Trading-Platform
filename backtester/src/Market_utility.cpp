#include "Market.hpp"

// Date constructor
DayDate::DayDate(const std::string &startDate, const std::string &date)
{
    Date initial = this->convertDate(startDate);
    this->date = this->convertDate(date);

    this->day = std::chrono::sys_days{this->date} - std::chrono::sys_days{initial};
}

Date DayDate::convertDate(const std::string &dateStr)
{
    int Year = std::stoi(dateStr.substr(0, 4));
    int Month = std::stoi(dateStr.substr(5, 2));
    int Day = std::stoi(dateStr.substr(8, 2));

    Date date{
        std::chrono::year{Year},
        std::chrono::month{static_cast<unsigned>(Month)},
        std::chrono::day{static_cast<unsigned>(Day)}};

    if (!date.ok())
        throw std::invalid_argument("Invalid date");

    return date;
}

// display date
void DayDate::display()
{
    std::cout << "Day:- " << this->day << " Date :- " << this->date.year() << "/"
              << this->date.month() << "/" << this->date.day() << "\n";
}

// PriceRecord Constructor
PriceRecord::PriceRecord(std::string Open, std::string High, std::string Low, std::string Close, std::string Volume)
{
    this->open = std::stoi(Open);
    this->high = std::stoi(High);
    this->low = std::stoi(Low);
    this->close = std::stoi(Close);
    this->volume = std::stoi(Volume);
}

// Print PriceRecord
void PriceRecord::display() const
{
    std::cout << "open " << this->open << " | "
              << "high " << this->high << " | " << "low " << this->low << " | "
              << "close " << this->close << " | " << "volume " << this->volume << " | \n";
}

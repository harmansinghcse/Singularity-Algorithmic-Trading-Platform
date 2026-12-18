#include "Market.hpp"

// Date default constructor
Date::Date() : Year(0), Month(0), Day(0) {}

// Date constructor
Date::Date(std::string date)
{
    this->Year = std::stoi(date.substr(0, 4));
    this->Month = std::stoi(date.substr(5, 2));
    this->Day = std::stoi(date.substr(8, 2));
}

// print date
void Date::display() const
{
    std::cout << this->Year << "/" << this->Month << "/" << this->Day << "\n";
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

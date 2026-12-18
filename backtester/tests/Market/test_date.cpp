#include <gtest/gtest.h>
#include "Market.hpp"

TEST(DateTest, ParsesValidDate)
{
    Date date("2026-12-18");

    EXPECT_EQ(date.Year, 2026);
    EXPECT_EQ(date.Month, 12);
    EXPECT_EQ(date.Day, 18);
}

TEST(DateTest, ParsesAnotherDate)
{
    Date date("2025-01-05");

    EXPECT_EQ(date.Year, 2025);
    EXPECT_EQ(date.Month, 1);
    EXPECT_EQ(date.Day, 5);
}

TEST(DateTest, HandlesLeapYear)
{
    Date date("2024-02-29");

    EXPECT_EQ(date.Day, 29);
}
#include <arrow/api.h>
#include <arrow/io/api.h>
#include <parquet/arrow/writer.h>
#include <parquet/properties.h>
#include <iostream>
#include <stdexcept>

static void checked(const arrow::Status &s) {
    if (!s.ok()) throw std::runtime_error(s.ToString());
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    try {
        arrow::Int32Builder ids;
        arrow::StringBuilder labels;
        checked(ids.Append(1));
        checked(ids.Append(2));
        checked(labels.Append("alpha"));
        checked(labels.Append("beta"));
        std::shared_ptr<arrow::Array> id, label;
        checked(ids.Finish(&id));
        checked(labels.Finish(&label));
        const auto schema = arrow::schema({arrow::field("id", arrow::int32()),
                                          arrow::field("label", arrow::utf8())});
        const auto table = arrow::Table::Make(schema, {id, label});
        auto opened = arrow::io::FileOutputStream::Open(argv[1]);
        if (!opened.ok()) throw std::runtime_error(opened.status().ToString());
        auto file = *opened;
        auto props = parquet::WriterProperties::Builder()
                         .compression(parquet::Compression::SNAPPY)->build();
        checked(parquet::arrow::WriteTable(*table, arrow::default_memory_pool(),
                                          file, 1, props));
        checked(file->Close());
        std::cout << "PARQUET_FIXTURE_PASS rows=2 rowgroups=2 codec=SNAPPY\n";
        return 0;
    } catch (const std::exception &e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}

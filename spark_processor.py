"""
Standalone Spark Data Processor
This script processes transaction data with Spark and populates the Spark Web UI
Author: Santhosh R (927623BAD098)
"""

import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum, avg, count, min as spark_min, max as spark_max
import time

def main():
    print("=" * 60)
    print("Blockchain Transaction Analyzer - Spark Processor")
    print("=" * 60)
    
    # Initialize Spark Session
    print("\n[1/9] Initializing Spark Session...")
    spark = SparkSession.builder \
        .appName("BlockchainTransactionAnalyzer_927623BAD098") \
        .config("spark.ui.enabled", "true") \
        .config("spark.ui.port", "4040") \
        .config("spark.sql.shuffle.partitions", "4") \
        .config("spark.driver.memory", "2g") \
        .config("spark.executor.memory", "2g") \
        .master("local[*]") \
        .getOrCreate()
    
    print("✅ Spark Session Started!")
    print(f"   Spark UI: http://localhost:4040")
    print(f"   Application ID: {spark.sparkContext.applicationId}")
    
    # Get CSV file path
    if len(sys.argv) > 1:
        csv_file = sys.argv[1]
    else:
        csv_file = "ssf_dataset.csv"
    
    print(f"\n[2/9] Loading data from: {csv_file}")
    df = spark.read.option("header", "true").option("inferSchema", "true").csv(csv_file)
    df.cache()
    
    # Job 1: Count records
    print("\n[3/9] Job 1: Counting records...")
    count = df.count()
    print(f"✅ Total Records: {count:,}")
    time.sleep(1)
    
    # Job 2: Show schema
    print("\n[4/9] Job 2: Analyzing schema...")
    df.printSchema()
    print(f"✅ Total Columns: {len(df.columns)}")
    time.sleep(1)
    
    # Job 3: Basic statistics
    print("\n[5/9] Job 3: Computing statistics...")
    df.describe().show()
    time.sleep(1)
    
    # Job 4: Aggregations
    print("\n[6/9] Job 4: Running aggregations...")
    # Find numeric columns
    numeric_cols = [field.name for field in df.schema.fields if str(field.dataType) in ['DoubleType', 'IntegerType', 'LongType', 'FloatType']]
    
    if numeric_cols:
        amount_col = numeric_cols[0]
        agg_result = df.agg(
            spark_sum(amount_col).alias("total"),
            avg(amount_col).alias("average"),
            spark_min(amount_col).alias("minimum"),
            spark_max(amount_col).alias("maximum")
        )
        print(f"✅ Aggregation Results for '{amount_col}':")
        agg_result.show()
    time.sleep(1)
    
    # Job 5: Group by analysis
    print("\n[7/9] Job 5: Group by analysis...")
    categorical_cols = [field.name for field in df.schema.fields if str(field.dataType) == 'StringType']
    
    if categorical_cols:
        cat_col = categorical_cols[0]
        group_result = df.groupBy(cat_col).count().orderBy(col("count").desc()).limit(10)
        print(f"✅ Top 10 by '{cat_col}':")
        group_result.show()
    time.sleep(1)
    
    # Job 6: Filtering
    print("\n[8/9] Job 6: Filtering data...")
    if numeric_cols:
        filtered = df.filter(col(amount_col) > 0)
        filtered.cache()
        filtered_count = filtered.count()
        print(f"✅ Filtered Records: {filtered_count:,}")
    time.sleep(1)
    
    # Job 7: Sorting
    print("\n[9/9] Job 7: Sorting data...")
    sorted_df = df.orderBy(df.columns[0]).limit(10)
    print(f"✅ Top 10 sorted records:")
    sorted_df.show()
    time.sleep(1)
    
    # Create temp view for SQL queries
    df.createOrReplaceTempView("transactions")
    
    # Job 8: SQL Query
    print("\n[BONUS] Job 8: Executing SQL query...")
    sql_result = spark.sql("SELECT COUNT(*) as total_count FROM transactions")
    sql_result.show()
    time.sleep(1)
    
    print("\n" + "=" * 60)
    print("✅ ALL SPARK JOBS COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"\n📊 Spark Web UI: http://localhost:4040/jobs/")
    print("   - Check Jobs tab to see all completed jobs")
    print("   - Check Stages tab to see detailed stages")
    print("   - Check Storage tab to see cached data")
    print("\n⚠️  Keep this script running to keep Spark UI active")
    print("   Press Ctrl+C to stop")
    
    # Keep Spark session alive
    try:
        while True:
            time.sleep(30)
    except KeyboardInterrupt:
        print("\n\n👋 Stopping Spark session...")
        spark.stop()
        print("✅ Spark session stopped")

if __name__ == "__main__":
    main()

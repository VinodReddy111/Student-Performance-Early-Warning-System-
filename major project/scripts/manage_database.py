"""
Database Management Utility
Provides command-line interface for database operations
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from modules.database_manager import DatabaseManager
import config

def print_header():
    """Print utility header"""
    print("\n" + "="*70)
    print(" " * 20 + "DATABASE MANAGEMENT UTILITY")
    print("="*70 + "\n")

def print_menu():
    """Print menu options"""
    print("\n📋 Available Operations:")
    print("-" * 70)
    print("1. View database statistics")
    print("2. List all students")
    print("3. Get high-risk students")
    print("4. Search student by ID")
    print("5. Export data to CSV")
    print("6. Clear all data (⚠️ WARNING)")
    print("7. View database info")
    print("0. Exit")
    print("-" * 70)

def view_statistics(db):
    """Display database statistics"""
    print("\n📊 Database Statistics:")
    print("-" * 70)
    
    stats = db.get_statistics()
    
    print(f"\n📚 Students:")
    print(f"   Total Count: {stats['students']['total_count']}")
    print(f"   Average Grade: {stats['students']['avg_grade']:.2f}")
    print(f"   Min Grade: {stats['students']['min_grade']}")
    print(f"   Max Grade: {stats['students']['max_grade']}")
    
    print(f"\n🎯 Predictions:")
    print(f"   Total Predictions: {stats['predictions']['total_count']}")
    print(f"   High Risk: {stats['predictions']['high_risk']} ({stats['predictions']['high_risk_pct']:.1f}%)")
    print(f"   Medium Risk: {stats['predictions']['medium_risk']} ({stats['predictions']['medium_risk_pct']:.1f}%)")
    print(f"   Low Risk: {stats['predictions']['low_risk']} ({stats['predictions']['low_risk_pct']:.1f}%)")
    
    print(f"\n⚙️ Engineered Features:")
    print(f"   Total Records: {stats['engineered_features']['total_count']}")
    
    print(f"\n🤖 Model Performance:")
    print(f"   Models Trained: {stats['model_performance']['total_models']}")
    if stats['model_performance']['best_model']:
        print(f"   Best Model: {stats['model_performance']['best_model']}")
        print(f"   Best R² Score: {stats['model_performance']['best_r2']:.4f}")

def list_students(db):
    """List all students"""
    print("\n👥 Loading Students...")
    print("-" * 70)
    
    students = db.load_students()
    
    if students is not None and len(students) > 0:
        print(f"\nTotal Students: {len(students)}")
        print("\nFirst 10 students:")
        print(students[['student_id', 'attendance_percentage', 'internal_marks', 
                       'final_grade', 'previous_grade']].head(10).to_string(index=False))
    else:
        print("❌ No students found in database")

def get_high_risk_students(db):
    """Get high-risk students"""
    print("\n🔴 High-Risk Students:")
    print("-" * 70)
    
    high_risk = db.get_high_risk_students()
    
    if high_risk is not None and len(high_risk) > 0:
        print(f"\nTotal High-Risk Students: {len(high_risk)}")
        print("\nStudents:")
        print(high_risk[['student_id', 'attendance_percentage', 'internal_marks', 
                        'predicted_grade', 'risk_level']].to_string(index=False))
    else:
        print("✅ No high-risk students found")

def search_student(db):
    """Search for a specific student"""
    try:
        student_id = input("\nEnter Student ID: ").strip()
        
        if not student_id:
            print("❌ Invalid student ID")
            return
        
        print(f"\n🔍 Searching for student: {student_id}")
        print("-" * 70)
        
        student = db.get_student_by_id(student_id)
        
        if student is not None and len(student) > 0:
            print("\n✅ Student Found:")
            for col in student.columns:
                print(f"   {col}: {student[col].iloc[0]}")
        else:
            print(f"❌ Student {student_id} not found")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def export_data(db):
    """Export database to CSV"""
    print("\n💾 Export Options:")
    print("-" * 70)
    print("1. Export all tables")
    print("2. Export students only")
    print("3. Export predictions only")
    print("4. Back to main menu")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'data', 'exports')
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        if choice == '1':
            db.export_to_csv(output_dir)
            print(f"✅ All tables exported to: {output_dir}")
        elif choice == '2':
            students = db.load_students()
            if students is not None:
                file_path = os.path.join(output_dir, 'students_export.csv')
                students.to_csv(file_path, index=False)
                print(f"✅ Students exported to: {file_path}")
        elif choice == '3':
            predictions = db.load_predictions()
            if predictions is not None:
                file_path = os.path.join(output_dir, 'predictions_export.csv')
                predictions.to_csv(file_path, index=False)
                print(f"✅ Predictions exported to: {file_path}")
        elif choice == '4':
            return
        else:
            print("❌ Invalid choice")
    
    except Exception as e:
        print(f"❌ Export failed: {str(e)}")

def clear_data(db):
    """Clear all data from database"""
    print("\n⚠️  WARNING: This will delete ALL data from the database!")
    print("-" * 70)
    
    confirm = input("Type 'DELETE ALL' to confirm: ").strip()
    
    if confirm == 'DELETE ALL':
        try:
            db.clear_all_data()
            print("✅ All data cleared from database")
        except Exception as e:
            print(f"❌ Error clearing data: {str(e)}")
    else:
        print("❌ Operation cancelled")

def view_db_info(db):
    """View database information"""
    print("\n💾 Database Information:")
    print("-" * 70)
    print(f"Location: {config.DATABASE_PATH}")
    print(f"Size: {os.path.getsize(config.DATABASE_PATH) / 1024:.2f} KB")
    print("\nTables:")
    print("  - students")
    print("  - predictions")
    print("  - engineered_features")
    print("  - model_performance")

def main():
    """Main function"""
    print_header()
    
    # Initialize database manager
    try:
        db = DatabaseManager()
        print(f"✅ Connected to database: {config.DATABASE_PATH}\n")
    except Exception as e:
        print(f"❌ Error connecting to database: {str(e)}")
        return
    
    while True:
        print_menu()
        choice = input("\nEnter your choice (0-7): ").strip()
        
        if choice == '0':
            print("\n👋 Goodbye!")
            break
        elif choice == '1':
            view_statistics(db)
        elif choice == '2':
            list_students(db)
        elif choice == '3':
            get_high_risk_students(db)
        elif choice == '4':
            search_student(db)
        elif choice == '5':
            export_data(db)
        elif choice == '6':
            clear_data(db)
        elif choice == '7':
            view_db_info(db)
        else:
            print("❌ Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()

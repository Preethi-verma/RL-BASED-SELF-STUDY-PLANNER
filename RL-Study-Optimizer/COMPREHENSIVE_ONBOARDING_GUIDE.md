# 🎓 Comprehensive Onboarding Flow - User Guide

## Overview
The comprehensive onboarding system guides new and existing students through a structured 6-step learning setup process. This ensures proper profile configuration, course selection, material upload, knowledge assessment, and personalized study plan generation.

---

## 📋 The 6-Step Onboarding Flow

### **Step 1: Education Level Selection** 🎓
**Purpose:** Determines the user's educational background

**Options:**
- 🏫 **School** (Secondary/High School)
- 🎓 **PUC** (Pre University Course)
- 🏢 **Degree** (Bachelor's degree or higher)

**Flow Logic:**
- If user selects **School** or **PUC**: Skips stream selection → Moves to course review
- If user selects **Degree**: Shows stream selection next

---

### **Step 2: Stream Selection** 🎯
**Purpose:** Specialization selection for degree-level students

**Only visible if:** Education level = Degree

**Available Streams:**
1. **🔬 Science**
   - Specialization: Physics, Chemistry, Mathematics, Biology
   - Use cases: Engineering, Medicine, Research
   
2. **💻 Engineering**
   - Specialization: Computer Science, Software Development, Algorithms
   - Use cases: Software development, DevOps, ML
   
3. **📊 Commerce**
   - Specialization: Economics, Accounting, Management
   - Use cases: Finance, Business, Entrepreneurship
   
4. **📚 Arts**
   - Specialization: History, Literature, Philosophy
   - Use cases: Teaching, Writing, Academia

**Flow Logic:**
- User selects stream → Redirected to course review
- Only degree-level students see this step
- Stream determines course options in next step

---

### **Step 3: Course Review & Registration** 📚
**Purpose:** Select and enroll in relevant courses

**How it works:**
1. System displays courses filtered by:
   - Education level (School/PUC/Degree)
   - Stream (if Degree selected)
   
2. **Course Display Information:**
   - Course Name
   - Course Code
   - Description/Overview
   - Duration (in weeks)

3. **Actions:**
   - **Back Button:** Return to stream selection (or level if no stream)
   - **Next Button:** Auto-enrolls in ALL displayed courses → Continues to material upload

**Example Filtering:**
- Science stream shows: Physics, Chemistry, Mathematics, Biology
- Commerce stream shows: Economics, Accounting, Business Management
- Engineering shows: Data Structures, Web Development, System Design

---

### **Step 4: Upload Study Materials** 📤
**Purpose:** Students upload course materials for analysis and assessment generation

**Supported Formats:**
- `.txt` (Text files) - **Recommended**
- `.pdf` (PDF documents)

**Minimum Requirement:**
- At least 50 words in the uploaded material

**Process:**
1. **Select Course:** Choose from enrolled courses
2. **Upload File:** Upload material related to that course
3. **Automatic Analysis:**
   - System analyzes content
   - Generates comprehension score (0-10)
   - Prepares quiz questions based on content

**Actions:**
- **Analyze & Generate Quiz:** Processes file → Moves to assessment step
- **Skip Material:** Bypasses material upload → Uses default quiz questions

**Example Files:**
- Class notes (.txt)
- Book chapters (.pdf)
- Study guides (.txt)
- Lecture summaries (.pdf)

---

### **Step 5: Knowledge Assessment** 📝
**Purpose:** Test student understanding of uploaded/default material

**Assessment Details:**
- **Number of Questions:** 5 questions minimum
- **Question Types:** Multiple choice (A, B, C, D)
- **Scoring:** Percentage-based (0-100%)
- **Time:** Self-paced, no time limit
- **Material:** Based on uploaded/analyzed content

**Scoring Logic:**
- Each correct answer = 20% (for 5 questions)
- Score determines difficulty level:
  - < 50%: Beginner level study plan
  - 50-70%: Intermediate level study plan
  - > 70%: Advanced level study plan

**Actions:**
- **Submit Assessment:** Finalizes score → Generates study plan

---

### **Step 6: Personalized Study Plan** 📅
**Purpose:** Generate and display customized learning schedule

**Study Plan Includes:**

#### **Dashboard Metrics:**
- 📊 Assessment Score: Your quiz performance percentage
- 📚 Enrolled Courses: Total courses registered
- 📈 Study Level: Beginner/Intermediate/Advanced

#### **Daily Study Recommendations:**
- Recommended daily study hours (1.5-3 hours based on score)
- Focus areas (weaker topics)
- Practice intensity level
- Review cycle frequency

#### **Weekly Schedule:**
- **Monday-Wednesday:** Learn new concepts
- **Thursday:** Practice problems
- **Friday-Saturday:** Revision and consolidation
- **Sunday:** Assessment and planning

#### **Available Resources:**
- Interactive practice sessions
- Video tutorials
- Peer discussion forums
- Weekly progress reviews

**Actions:**
- **Back Button:** Review/modify assessment
- **Complete Onboarding Button:** Finalize setup → Returns to dashboard

---

## 🔄 Complete User Journey Map

```
START
  ↓
[Step 1] Education Level Selection
  ↓
  ├─→ School/PUC?  → Skip stream → [Step 3]
  │
  └─→ Degree?      → [Step 2]
                        ↓
                    Stream Selection
                        ↓
                    [Step 3]
                        ↓
Course Review & Auto-Enrollment
  ↓
[Step 4] Upload Materials (Optional)
  ├─→ Upload file? → Analyze → [Step 5]
  │
  └─→ Skip?        → [Step 5]
  ↓
[Step 5] Take Assessment Quiz
  ↓
Submit → Score Calculated
  ↓
[Step 6] View Personalized Study Plan
  ↓
Complete Onboarding
  ↓
DASHBOARD (Home Page)
```

---

## 📊 Database Schema for Onboarding

### **education_levels table**
```
- level_id (Primary Key)
- level_name (School/PUC/Degree)
- description
- difficulty
```

### **streams table** (Degree specializations)
```
- stream_id (Primary Key)
- stream_name (Science/Commerce/Arts/Engineering)
- level_id (Foreign Key to education_levels)
- description
```

### **courses table**
```
- course_id (Primary Key)
- course_name
- course_code
- level_id (Foreign Key)
- stream_id (Foreign Key, nullable)
- description
- duration_weeks
```

### **user_education_profile table**
```
- profile_id (Primary Key)
- user_id (Foreign Key)
- level_id (Foreign Key)
- stream_id (Foreign Key, nullable)
- created_at
- updated_at
```

### **user_courses table**
```
- user_id (Foreign Key)
- course_id (Foreign Key)
- status (active/completed/paused)
- enrollement_date
```

### **documents table**
```
- document_id (Primary Key)
- user_id (Foreign Key)
- course_id (Foreign Key)
- file_name
- content_preview
- upload_date
```

### **assessments table**
```
- assessment_id (Primary Key)
- user_id (Foreign Key)
- course_id (Foreign Key)
- score (percentage)
- answers (JSON)
- created_at
```

---

## 🔧 Technical Implementation

### **Session State Variables**
```python
st.session_state.onboard_step          # Current step (1-6)
st.session_state.selected_level        # "School"/"PUC"/"Degree"
st.session_state.selected_level_id     # Level ID from DB
st.session_state.selected_stream       # Stream name if Degree
st.session_state.enrolled_courses      # List of course objects
st.session_state.onboarding_complete   # Boolean completion flag
st.session_state.material_content      # Uploaded file content
st.session_state.material_course       # Selected course for material
st.session_state.analysis_score        # LLM analysis score (0-10)
st.session_state.quiz_score            # Assessment score (0-100)
```

### **Key Database Methods**

#### **Get Education Levels**
```python
db.get_education_levels() 
# Returns: [{level_id, level_name, description, difficulty}, ...]
```

#### **Get Streams for Level**
```python
db.get_streams(level_id=3)
# Returns: [{stream_id, stream_name, level_id, description}, ...]
```

#### **Get Courses for Level**
```python
db.get_courses_for_level(level_id=3)
# Returns: [{course_id, course_name, course_code, description, duration_weeks}, ...]
```

#### **Get Courses for Stream**
```python
db.get_courses_for_stream(stream_id=1)
# Returns: [Courses filtered by stream]
```

#### **Enroll Student in Courses**
```python
db.enroll_student_in_courses(user_id=5, course_ids=[1, 2, 3, 4])
# Returns: Boolean (success/failure)
```

#### **Create Education Profile**
```python
db.create_education_profile(user_id=5, level_id=3, stream_id=2)
# Returns: Profile object with IDs
```

---

## 🚀 How to Access Comprehensive Onboarding

### **From Dashboard:**
1. **Login** to your student account
2. **Sidebar Navigation** → Click **🎓 Complete Onboarding**
   - OR navigate manually via home page
3. **Follow** the 6-step flow
4. **Complete** and return to dashboard

### **First-Time Users:**
- New accounts skip standard onboarding
- Redirected to dashboard
- Can access comprehensive onboarding anytime

---

## ✅ Data Validation Points

### **Step 1 (Education Level)**
- ✓ Must select one option

### **Step 2 (Stream Selection)**
- ✓ Only shown for Degree level
- ✓ Must select stream to proceed

### **Step 3 (Course Review)**
- ✓ Displays filtered courses only
- ✓ Auto-enrolls all displayed courses
- ✓ Cannot proceed without courses

### **Step 4 (Material Upload)**
- ✓ File type validation (txt/pdf)
- ✓ Minimum content length (50 words)
- ✓ Optional step (can skip)

### **Step 5 (Assessment)**
- ✓ All questions must be answered
- ✓ Each answer is selected
- ✓ Score calculated automatically

### **Step 6 (Study Plan)**
- ✓ Display only
- ✓ Completion button finalizes flow
- ✓ Data saved to database

---

## 🎯 Key Features

✅ **Intelligent Filtering**
- Courses shown based on education level + stream
- Prevents course overload

✅ **Automated Enrollment**
- One-click enrollment for all filtered courses
- No manual selection confusion

✅ **LLM-Powered Analysis**
- Document understanding
- Smart quiz generation
- Content-aware questions

✅ **Personalized Plans**
- Score-based difficulty
- Adaptive resources
- Weekly schedules

✅ **Progress Tracking**
- Assessment scores saved
- Study plan persistence
- Performance metrics

✅ **Mobile-Friendly**
- Responsive Streamlit UI
- Touch-optimized buttons
- Clear progress indicators

---

## 📈 Success Metrics

**After completing onboarding, students have:**
- ✓ Defined education level
- ✓ Selected stream (if applicable)
- ✓ Enrolled in relevant courses
- ✓ Understanding of their knowledge gaps
- ✓ Personalized study schedule
- ✓ Resources for learning
- ✓ Clear learning objectives

---

## 🔗 Integration with Other Features

### **Progress Dashboard**
- Shows study plan adherence
- Tracks assessment scores
- Performance trends

### **Assessment System**
- Uses uploaded materials
- Generates courses-specific quizzes
- Tracks improvement

### **Study Plan Generator**
- Uses assessment scores
- Generates daily/weekly schedules
- Recommends resources

### **Document Upload**
- Accepts ongoing materials
- Continuous analysis
- Additional assessments

### **Feedback System**
- Adaptive recommendations
- Performance alerts
- Pattern recognition

---

## ⚠️ Troubleshooting

**Q: Can't see stream selection?**
- A: Make sure you selected "Degree" in step 1

**Q: No courses showing?**
- A: Complete stream selection or check database for course data

**Q: Quiz won't submit?**
- A: Ensure all questions are answered

**Q: Study plan not showing scores?**
- A: Complete assessment first

---

## 🎓 Conclusion

The comprehensive onboarding flow ensures every student:
1. Identifies their education level correctly
2. Selects appropriate stream (for degree students)
3. Gets relevant course recommendations
4. Completes knowledge assessment
5. Receives personalized study plan

This creates a smooth, data-driven learning path customized to each student's needs!

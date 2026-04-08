# 🚀 Quick Testing & Deployment Guide

## ✅ Current Status
- **App Status:** Running at http://localhost:8506
- **Syntax Check:** ✓ PASSED (No errors)
- **Database:** ✓ Connected
- **New Feature:** 🎓 Comprehensive Onboarding (6-Step Flow)

---

## 🧪 How to Test the Comprehensive Onboarding

### **Step 0: Ensure Dashboard is Running**
```bash
# Terminal 1: Run dashboard
cd app
python -m streamlit run pro_dashboard.py

# Should show:
# Local URL: http://localhost:8506
```

### **Step 1: Access Dashboard**
- Open browser → http://localhost:8506
- You should see **LOGIN** page

### **Step 2: Login or Register**
**Test Account 1 (Existing):**
```
Username: test_student
Password: password123
```

**Or Register New:**
- Click "New User" tab
- Fill form:
  - Username: test_student_2
  - Email: student@test.com
  - Password: securepass123
  - Confirm: securepass123
- Click "Continue to Setup"

### **Step 3: After Login**
You should see:
- Sidebar with 6+ buttons
- **NEW BUTTON:** 🎓 **Complete Onboarding** (second item)
- Click it to start 6-step flow

### **Step 4: Test Each Step**

#### **Step 1 - Education Level Selection**
Expected:
- 3 buttons: 🏫 School, 🎓 PUC, 🏢 Degree
- Progress indicator: "Step 1/6"
- Click one (try "🏢 Degree")

#### **Step 2 - Stream Selection** (Only if Degree selected)
Expected:
- 4 stream cards: Science, Engineering, Commerce, Arts
- Progress indicator: "Step 2/6"
- Click "🔬 Science" to test

#### **Step 3 - Course Review**
Expected:
- Shows science courses (Physics, Chemistry, etc.)
- Progress indicator: "Step 3/6"
- "Back" button and "Next" button
- Click "Next: Upload Materials"

#### **Step 4 - Material Upload**
Expected:
- Dropdown: "Select course" (with your enrolled courses)
- File uploader: "Upload (TXT, PDF)"
- Progress indicator: "Step 4/6"
- Option to skip or upload file
- Test: Skip for now → Click "⏭️ Skip Material"

#### **Step 5 - Assessment Quiz**
Expected:
- 5 questions displayed
- Multiple choice answers (A, B, C, D)
- Progress indicator: "Step 5/6"
- Click random answers
- Click "✅ Submit Assessment"

#### **Step 6 - Study Plan**
Expected:
- 3 metric cards (Assessment Score, Courses, Level)
- Study recommendations
- Weekly schedule
- Resources list
- Progress indicator: "Step 6/6"
- Button: "✅ Complete Onboarding"
- Click to finish

### **Step 5: Verify Completion**
After completing onboarding:
- ✓ Redirects to home page
- ✓ Can see "My Profile" page with new courses enrolled
- ✓ Can view Study Plans page
- ✓ Can start "Assessment Test"

---

## 🔍 Detailed Test Cases

### **Test Case 1: School Level Flow**
```
1. Select "🏫 School" in Step 1
   → Should SKIP Step 2 (no streams)
   → Go directly to Step 3 (courses)
   
2. Step 3: View School courses
   → Should show school-level courses
   
3. Continue through Steps 4-6
```

### **Test Case 2: Degree + Science Stream**
```
1. Select "🏢 Degree"
   → Show Step 2
   
2. Select "🔬 Science"
   
3. Step 3: Science Courses Only
   - Physics
   - Chemistry
   - Mathematics
   - Biology
   
4. Auto-enroll all
```

### **Test Case 3: Material Upload + Quiz**
```
1. In Step 4: Upload file
   - Create test_notes.txt:
     "Physics is the study of matter and energy.
      Newton's three laws... [50+ words]"
   
2. Upload and click "🔍 Analyze & Generate Quiz"
   
3. Should show quiz questions based on content
   
4. Answer questions and submit
   
5. Step 6: Check score displayed
```

### **Test Case 4: Without Material Upload**
```
1. Step 4: Skip material upload
   
2. Step 5: Generic assessment shows
   
3. Answer questions
   
4. Step 6: Study plan generated with default score
```

---

## 📊 Expected Data in Database

### **After Completing Onboarding:**

#### **user_education_profile Table:**
```
user_id: 5
level_id: 3 (Degree)
stream_id: 1 (Science)
```

#### **user_courses Table:**
```
user_id: 5, course_id: 1 (Physics) - status: active
user_id: 5, course_id: 2 (Chemistry) - status: active
user_id: 5, course_id: 3 (Mathematics) - status: active
user_id: 5, course_id: 4 (Biology) - status: active
```

#### **assessments Table:**
```
user_id: 5
course_id: 1
score: 78 (example)
```

---

## 🐛 Troubleshooting

### **Issue: "🎓 Complete Onboarding" button not showing**
**Solution:**
1. Refresh page (Ctrl+R)
2. Re-login
3. Check sidebar loading

### **Issue: Step 2 (Streams) not showing after Degree selection**
**Solution:**
1. Click "Back" button
2. Select "Degree" again
3. Should show streams

### **Issue: No courses showing in Step 3**
**Solution:**
1. Verify database has courses for that level
2. Run: `sqlite3 study_system.db "SELECT * FROM courses WHERE level_id=3;"`
3. Check stream filtering logic

### **Issue: Material upload not working**
**Solution:**
1. File must be .txt or .pdf
2. Content must be 50+ words
3. Try with simple text file first

### **Issue: Quiz not generating from material**
**Solution:**
1. Check DocumentEvaluator is initialized
2. Verify LLM API connection
3. Check document_evaluator.py import

### **Issue: Back to Dashboard not working**
**Solution:**
1. Click "Home" button in sidebar
2. Or use browser back button

---

## 📈 Analytics to Check

### **Session State Variables** (View in browser console)
```javascript
// Open browser DevTools (F12)
// Go to Console
// Check if these exist:
// - st.session_state.onboard_step (should be 1-6)
// - st.session_state.selected_level (School/PUC/Degree)
// - st.session_state.selected_stream (if degree)
```

### **Database Queries to Verify**
```bash
# Open terminal
sqlite3 study_system.db

# Check education levels
SELECT * FROM education_levels;

# Check streams
SELECT * FROM streams;

# Check courses for Science stream
SELECT * FROM courses WHERE stream_id = 1;

# Check user enrollment
SELECT * FROM user_courses WHERE user_id = 5;

# Check assessments
SELECT * FROM assessments WHERE user_id = 5;
```

---

## 🎓 Full Testing Checklist

### **UI Components**
- [ ] Step 1 buttons visible
- [ ] Step 2 only shows for Degree
- [ ] Course cards display correctly
- [ ] Material upload works
- [ ] Quiz questions appear
- [ ] Study plan displays
- [ ] Progress indicators correct

### **Functionality**
- [ ] Level selection saves to DB
- [ ] Stream filtered courses correctly
- [ ] Auto-enrollment works
- [ ] Material analysis functions
- [ ] Quiz auto-generates
- [ ] Scoring calculation correct
- [ ] Study plan personalizes by score

### **Database**
- [ ] education_levels populated
- [ ] streams populated
- [ ] courses exist with level/stream info
- [ ] user_education_profile updated
- [ ] user_courses populated on enrollment
- [ ] assessments recorded

### **Navigation**
- [ ] Forward buttons work
- [ ] Back buttons work
- [ ] Skip buttons work
- [ ] Completion returns to dashboard
- [ ] Page reloads don't break flow

### **Edge Cases**
- [ ] Non-degree students skip streams
- [ ] No courses enrolled shows error gracefully
- [ ] File upload validation works
- [ ] Content word count validated
- [ ] Quiz submission validation works

---

## 🚀 Ready for Hackathon!

### **What to Highlight:**
1. **Sequential Flow:** Logical step-by-step process
2. **Intelligent Filtering:** Stream-based course selection
3. **LLM Integration:** Automated material analysis
4. **Personalization:** Score-based study plans
5. **Database Persistence:** Data saved across sessions
6. **Production Quality:** Error handling, validation

### **Demo Script:**
1. Show login page
2. Register new student
3. Click "🎓 Complete Onboarding"
4. Go through 6 steps (take ~5 minutes)
5. Show database entries created
6. Show Study Plan page with saved data
7. Highlight different features:
   - Stream-specific courses
   - Auto-enrollment
   - Material analysis
   - Quiz generation
   - Personalized recommendations

---

## 📞 Support Commands

### **Restart Dashboard**
```bash
# Kill existing process (if needed)
# Ctrl+C in terminal

# Restart
cd app
python -m streamlit run pro_dashboard.py
```

### **Check Database**
```bash
cd /path/to/RL-Study-Optimizer
sqlite3 study_system.db
.tables  # List all tables
SELECT COUNT(*) FROM assessments;  # Row count
```

### **View Logs**
```bash
# Streamlit logs are in console output
# Also check:
# ~/.streamlit/logs/  (on Linux/Mac)
# %USERPROFILE%\.streamlit\logs\  (on Windows)
```

---

## ✅ Final Checklist Before Demo

- [ ] Dashboard running without errors
- [ ] All 6-step flow accessible
- [ ] Sample student data in database
- [ ] Material upload working
- [ ] Quiz generation functional
- [ ] Study plan displays correctly
- [ ] Multiple test accounts ready
- [ ] Documentation printed/available
- [ ] Visuals prepared (screenshots/recording)
- [ ] Talking points planned

---

## 🎯 Success Criteria

**Your comprehensive onboarding is successful when:**

1. ✅ New students can complete Level → Stream → Courses → Material → Quiz → Study Plan
2. ✅ Each step validates and saves data to database
3. ✅ Stream selection filters courses correctly
4. ✅ Material upload generates meaningful quiz
5. ✅ Study plan personalizes based on score
6. ✅ Data persists after session refresh
7. ✅ UI is intuitive and responsive
8. ✅ All error cases handled gracefully
9. ✅ Performance is good (< 2 sec per step)
10. ✅ Documentation is clear and complete

**If all ✅ checked → READY FOR HACKATHON! 🚀**

---

## 📋 Reference Links

- Main Dashboard: http://localhost:8506
- Dashboard Code: `app/pro_dashboard.py`
- Onboarding Code: `app/comprehensive_onboarding.py`
- Full Guide: `COMPREHENSIVE_ONBOARDING_GUIDE.md`
- Requirements Mapping: `COMPREHENSIVE_ONBOARDING_SUMMARY.md`


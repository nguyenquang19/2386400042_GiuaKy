"""Generate formatted TOEIC Reading Test 03 (.docx) with [2386400042_...] tags.

Student ID: 2386400042 - Nguyễn Phan Quang
Contains all 100 questions (101-200) transcribed from RC Test 03 PDF:
  - Part 5: Q101-Q130 (30 standalone questions)
  - Part 6: Q131-Q146 (4 passages, 16 questions)
  - Part 7: Q147-Q200 (15 passages/sets, 54 questions)
"""

from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor

TAG = "2386400042"
OUTPUT_PATH = Path(r"e:\Anh\2386400042_GiuaKy\docs\2386400042_TOEIC_Test03.docx")

# Tuple format: (q_num, q_text, [A, B, C, D], correct_opt, hint_vi, shuffle_q, shuffle_a)
PART5 = [
    (101, "York Development Corporation marked the ------- of the Ford Road office complex with a ribbon-cutting ceremony.",
     ["opens", "opening", "opened", "openly"], "B",
     "Sau mạo từ 'the' và trước giới từ 'of' cần một danh từ → chọn (B) opening (lễ khai trương).", "YES", "YES"),
    (102, "Staff at the Bismarck Hotel were ------- helpful to us during our stay.",
     ["quite", "enough", "far", "early"], "A",
     "Trước tính từ 'helpful' cần trạng từ chỉ mức độ → 'quite helpful' (khá nhiệt tình, hữu ích). 'enough' đứng sau tính từ.", "YES", "YES"),
    (103, "Ms. Luo will explain some possible consequences of the ------- merger with the Wilson-Peek Corporation.",
     ["proposed", "proposal", "proposition", "proposing"], "A",
     "Cần tính từ/quá khứ phân từ bổ nghĩa cho danh từ 'merger' (sự sáp nhập được đề xuất) → (A) proposed.", "YES", "YES"),
    (104, "The Springdale supermarket survey ------- will be released a week after they are evaluated.",
     ["events", "stores", "results", "coupons"], "C",
     "Cụm danh từ chuẩn 'survey results' (kết quả khảo sát) phù hợp với 'evaluated' và 'released'.", "YES", "YES"),
    (105, "The new printer operates more ------- than the previous model did.",
     ["quickest", "quickness", "quick", "quickly"], "D",
     "Sau động từ thường 'operates' và trong cấu trúc so sánh hơn 'more ... than' cần trạng từ → (D) quickly.", "YES", "YES"),
    (106, "Here at Vanguard Buying Club, ------- help members find quality merchandise at the lowest possible prices.",
     ["us", "our", "we", "ourselves"], "C",
     "Chỗ trống làm chủ ngữ trước động từ 'help' nên cần đại từ nhân xưng chủ ngữ → (C) we.", "YES", "YES"),
    (107, "Management announced that all salespeople would be receiving a bonus this year, ------- in time for summer vacations.",
     ["just", "as", "only", "by"], "A",
     "Thành ngữ 'just in time for...' nghĩa là vừa kịp lúc cho dịp gì (kỳ nghỉ hè).", "YES", "YES"),
    (108, "According to Florida Digital Designer Magazine, many graphic designers do not consider ------- to be traditional artists.",
     ["it", "their", "themselves", "itself"], "C",
     "Chủ ngữ số nhiều 'many graphic designers' và tân ngữ chỉ chính họ → dùng đại từ phản thân số nhiều (C) themselves.", "YES", "YES"),
    (109, "A wooden bridge crossing the wading pond ------- to the hotel's nine-hole golf course.",
     ["prepares", "leads", "presents", "takes"], "B",
     "Cấu trúc 'lead to + địa điểm' nghĩa là dẫn tới sân golf 9 lỗ của khách sạn.", "YES", "YES"),
    (110, "A special sale on stationery ------- on the Write Things Web site yesterday.",
     ["was announced", "announced", "was announcing", "to announce"], "A",
     "Chủ ngữ chỉ vật 'A special sale' chịu tác động, có trạng từ quá khứ 'yesterday' → bị động quá khứ đơn (A) was announced.", "YES", "YES"),
    (111, "All produce transported by Gocargo Trucking is refrigerated ------- upon pickup to prevent spoilage.",
     ["lately", "promptly", "potentially", "clearly"], "B",
     "Về nghĩa: nông sản được làm lạnh ngay lập tức khi lấy hàng để tránh hư hỏng → (B) promptly.", "YES", "YES"),
    (112, "The Ferrera Museum plans to exhibit a collection of Lucia Almeida's most ------- sculptures.",
     ["innovative", "innovation", "innovatively", "innovate"], "A",
     "Sau 'most' và trước danh từ 'sculptures' cần tính từ → (A) innovative (sáng tạo, đột phá).", "YES", "YES"),
    (113, "The bank's cashier windows are open daily from 8:00 A.M. to 4:00 P.M. ------- on Sundays.",
     ["except", "until", "nor", "yet"], "A",
     "Mở cửa hằng ngày từ 8h–16h ngoại trừ Chủ nhật → (A) except (on Sundays).", "YES", "YES"),
    (114, "Inventory control and warehousing strategies ------- within the responsibilities of the supply chain manager.",
     ["have", "cover", "mark", "fall"], "D",
     "Cụm cố định 'fall within someone's responsibilities' = thuộc phạm vi trách nhiệm của ai.", "YES", "YES"),
    (115, "Of all the truck models available today, it can be difficult to figure out ------- would best suit your company's needs.",
     ["when", "why", "which", "where"], "C",
     "Cần đại từ nghi vấn chỉ lựa chọn trong số các mẫu xe tải ('Of all the truck models') → (C) which.", "YES", "YES"),
    (116, "CEO Yoshiro Kasai has expressed complete faith in Fairway Maritime's ------- to deliver the product on time.",
     ["belief", "measure", "problem", "ability"], "D",
     "Cụm 'ability to do something' (khả năng giao hàng đúng hạn) hợp nghĩa nhất với 'faith in...'.", "YES", "YES"),
    (117, "At Derwin Securities, trainees alternate ------- attending information sessions and working closely with assigned mentors.",
     ["along", "against", "between", "near"], "C",
     "Cấu trúc 'alternate between A and B' = luân phiên giữa A và B.", "YES", "YES"),
    (118, "Company Vice President Astrid Barretto had no ------- to being considered for the position of CEO.",
     ["objected", "objecting", "objects", "objection"], "D",
     "Sau 'no' và trước giới từ 'to' cần danh từ → 'have no objection to...' (không phản đối).", "YES", "YES"),
    (119, "Belinda McKay fans who are ------- to the author's formal writing style will be surprised by her latest biography.",
     ["fortunate", "readable", "comparable", "accustomed"], "D",
     "Cụm tính từ 'be accustomed to + N/V-ing' = quen với phong cách viết trang trọng của tác giả.", "YES", "YES"),
    (120, "The Southeast Asia Business Convention will feature ------- known and respected leaders from countries across the region.",
     ["widen", "wider", "widely", "wide"], "C",
     "Trước phân từ/tính từ 'known' cần trạng từ → cụm cố định 'widely known' (được biết đến rộng rãi).", "YES", "YES"),
    (121, "------- the high cost of fuel, customers are buying smaller, more efficient cars.",
     ["Together with", "Instead of", "As well as", "Because of"], "D",
     "Chỉ nguyên nhân: do chi phí nhiên liệu cao nên khách mua xe nhỏ tiết kiệm hơn → (D) Because of.", "YES", "YES"),
    (122, "Over the past ten years, Bellworth Medical Clinic ------- Atlan Protection officers for all security needs.",
     ["is hiring", "were hiring", "has hired", "was hired"], "C",
     "Dấu hiệu 'Over the past ten years' dùng thì hiện tại hoàn thành chủ động → (C) has hired.", "YES", "YES"),
    (123, "The driver will make three ------- to deliver the package before it is returned to our warehouse.",
     ["attempts", "pursuits", "aims", "experiences"], "A",
     "Cụm động từ 'make attempts to do sth' = nỗ lực/thử giao hàng ba lần.", "YES", "YES"),
    (124, "We congratulate all Riverside employees, whose ------- effort has resulted in a 20 percent reduction in waste disposal costs.",
     ["collect", "collective", "collects", "collector"], "B",
     "Sau tính từ sở hữu 'whose' và trước danh từ 'effort' cần tính từ → 'collective effort' (nỗ lực tập thể).", "YES", "YES"),
    (125, "Andrzej Ptak's photography Web site will be available online ------- we have finished organizing and cataloging his work.",
     ["how", "once", "so too", "not only"], "B",
     "Liên từ thời gian 'once' = ngay khi chúng tôi hoàn tất việc sắp xếp và phân loại tác phẩm.", "YES", "YES"),
    (126, "The initial feedback from early buyers of the Sunbell XC2 mobile phone indicates that they found it ------- to use.",
     ["conveniences", "conveniently", "convenience", "convenient"], "D",
     "Cấu trúc 'find + O + adj' (thấy nó thuận tiện khi sử dụng) → tính từ (D) convenient.", "YES", "YES"),
    (127, "------- space in the bathroom was limited, the contractor managed to fit in two sinks and a shower.",
     ["Both", "So that", "Whether", "Even though"], "D",
     "Hai mệnh đề tương phản (không gian hạn chế nhưng vẫn lắp được 2 bồn rửa và vòi sen) → (D) Even though.", "YES", "YES"),
    (128, "The staff must ------- as much market-research data as possible before planning the advertising campaign.",
     ["equip", "compile", "endorse", "compose"], "B",
     "Nghĩa phù hợp: tổng hợp/thu thập dữ liệu nghiên cứu thị trường → (B) compile.", "YES", "YES"),
    (129, "------- a national holiday falls on a Thursday, the Barstow Company allows employees to take off Friday as well.",
     ["Even", "For", "Nearly", "Whenever"], "D",
     "Cần liên từ đứng đầu mệnh đề phụ nghĩa 'bất cứ khi nào ngày lễ rơi vào thứ Năm' → (D) Whenever.", "YES", "YES"),
    (130, "------- materials for the advanced Farsi course include an audio CD and a DVD.",
     ["Supplementary", "Consequential", "Persistent", "Cooperative"], "A",
     "Cụm từ chuẩn giáo dục: 'supplementary materials' = tài liệu bổ sung (CD âm thanh và DVD).", "YES", "YES"),
]

PART6_PASSAGES = [
    {
        "title": "Questions 131-134 refer to the following article.",
        "content": (
            "(3 September)—Five years ago, Brian Trang signed a five-year lease to open his restaurant, "
            "Trang's Bistro, at 30 Luray Place. Mr. Trang admits that the first two years of operation were quite "
            "------- [131]. \"We offer spicy food from Vietnam's central region,\" he explains. \"We didn't do well at first "
            "------- [132] the cuisine is based on unfamiliar herbs and hot flavors. It took a while to catch on with "
            "customers.\" But Mr. Trang was confident the food would gain in popularity, and he was correct.\n"
            "------- [133]. Mr. Trang has just signed another five-year lease, and he is planning ------- [134] the space next year."
        ),
        "questions": [
            (131, "Question 131 (choose the best word to fill blank [131])",
             ["competitive", "potential", "challenging", "rewarding"], "C",
             "Câu sau nói 'We didn't do well at first' → hai năm đầu khá thử thách (challenging).", "NO", "YES"),
            (132, "Question 132 (choose the best word to fill blank [132])",
             ["because", "unless", "despite", "besides"], "A",
             "Sau chỗ trống là một mệnh đề chỉ nguyên nhân ('the cuisine is based on...') → liên từ (A) because.", "NO", "YES"),
            (133, "Question 133 (choose the best sentence to fill blank [133])",
             ["Originally from Hue, Mr. Trang moved to London at age five with his family.",
              "Reservations at Trang's Bistro must now be made a week in advance.",
              "This situation was not expected to last so long.",
              "The restaurant will relocate in March."], "B",
             "Đoạn trước nói món ăn ngày càng nổi tiếng; câu sau nói ký tiếp hợp đồng 5 năm → (B) giờ phải đặt bàn trước cả tuần (chứng tỏ rất đông khách).", "NO", "YES"),
            (134, "Question 134 (choose the best option to fill blank [134])",
             ["renovate", "being renovated", "renovates", "to renovate"], "D",
             "Cấu trúc 'plan + to V' = lên kế hoạch cải tạo không gian vào năm sau → (D) to renovate.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 135-138 refer to the following excerpt from a manual.",
        "content": (
            "This manual provides guidelines for inventory control at Malanta facilities. Our advanced "
            "manufacturing procedures depend on ------- [135] inventory control. Only by maintaining a precise flow "
            "of inventory ------- [136] minimize costs and ensure prompt shipments. To achieve this goal, we must "
            "avoid shortages. When stock is in the correct location at the time it is ordered, shipments are "
            "made at regular shipping costs and within estimated time frames. ------- [137]. Therefore, the "
            "procedures in this manual must always be faithfully ------- [138]."
        ),
        "questions": [
            (135, "Question 135 (choose the best word to fill blank [135])",
             ["accurate", "seasonal", "expensive", "industrialized"], "A",
             "Cụm từ chuyên ngành: 'accurate inventory control' = kiểm soát hàng tồn kho chính xác.", "NO", "YES"),
            (136, "Question 136 (choose the best phrase to fill blank [136])",
             ["is able to", "to be able", "our ability to", "are we able to"], "D",
             "Câu bắt đầu bằng 'Only by + V-ing' nên bắt buộc phải đảo ngữ: 'are we able to minimize...' → (D).", "NO", "YES"),
            (137, "Question 137 (choose the best sentence to fill blank [137])",
             ["We have calculated the costs for you.",
              "Please allow at least two weeks for delivery.",
              "Unfortunately, some items are currently not in stock.",
              "However, this is not possible when unexpected shortages occur."], "D",
             "Câu trước nói khi còn hàng sẽ giao đúng hạn/chi phí chuẩn; câu sau có 'Therefore' → (D) nối mạch đối lập nếu thiếu hàng đột xuất.", "NO", "YES"),
            (138, "Question 138 (choose the best word to fill blank [138])",
             ["implemented", "reproduced", "corrected", "recorded"], "A",
             "Cụm 'procedures must be faithfully implemented' = các quy trình phải được thực hiện nghiêm túc.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 139-142 refer to the following e-mail.",
        "content": (
            "To: Alan Porto <aporto@silverwing.ky>\n"
            "From: Tuchman's Billing <billing@tuchmans.ky>\n"
            "Subject: Autopay\n"
            "Date: 19 February\n\n"
            "Dear Mr. Porto:\n"
            "Congratulations on your recent ------- [139] in Tuchman's Autopay system. Thank you for signing up for "
            "this convenient billing system. Your automatic payments will begin with the next billing cycle on "
            "1 March. ------- [140]. Your statements will come to you electronically and your payment will be "
            "deducted from your designated bank account. You may ------- [141] the account from which the funds "
            "are withdrawn. Simply log in to the My Account section on our Web site https://www.tuchmans.ky, "
            "select Autopay, and follow the instructions to enter the alternate account information. Please "
            "contact customer service if you have ------- [142] using Tuchman's Autopay.\n\n"
            "Tuchman's Billing Department"
        ),
        "questions": [
            (139, "Question 139 (choose the best word to fill blank [139])",
             ["enroll", "enrolled", "enrolls", "enrollment"], "D",
             "Sau tính từ 'recent' và trước 'in' cần danh từ → (D) enrollment (sự đăng ký).", "NO", "YES"),
            (140, "Question 140 (choose the best sentence to fill blank [140])",
             ["Our billing clerks are happy to serve you.",
              "You will no longer receive a bill by post.",
              "We appreciate our loyal customers.",
              "Take advantage of our special offers."], "B",
             "Câu sau nói 'Your statements will come to you electronically' → khớp với (B) sẽ không còn nhận hóa đơn giấy qua bưu điện.", "NO", "YES"),
            (141, "Question 141 (choose the best word to fill blank [141])",
             ["own", "settle", "open", "change"], "D",
             "Câu sau hướng dẫn nhập 'alternate account information' (tài khoản thay thế) → (D) change (thay đổi tài khoản).", "NO", "YES"),
            (142, "Question 142 (choose the best phrase to fill blank [142])",
             ["any difficulties", "more difficult", "the difficulty", "too difficult"], "A",
             "Cấu trúc cố định: 'have any difficulties (in) doing sth' = gặp bất kỳ khó khăn nào khi sử dụng.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 143-146 refer to the following letter.",
        "content": (
            "12 December\n"
            "Lenny Howe\n"
            "222 Easton Boulevard\n"
            "Port Douglas QLD 4877\n\n"
            "Dear Mr. Howe,\n"
            "The Irwin Neighbourhood Association is proud to ------- [143] a summer event called Park Fest, to be "
            "held at Fern Park on 10 January, from 1 P.M. to 8 P.M. Park Fest will feature numerous "
            "family-friendly activities and a delicious picnic dinner to be served at 6 P.M. A per person fee of "
            "ten dollars will be collected. The proceeds will ------- [144] go towards a park enhancement project. "
            "The plan is to hire a contractor to landscape the park grounds, while a smaller portion will be "
            "spent on an advertising campaign. This event ------- [145] to be great fun. ------- [146].\n\n"
            "Regards,\n"
            "Faye Mason-Jones\n"
            "Director, Irwin Neighbourhood Association"
        ),
        "questions": [
            (143, "Question 143 (choose the best word to fill blank [143])",
             ["announce", "admit", "recall", "state"], "A",
             "Cụm 'is proud to announce a summer event' = tự hào thông báo sự kiện mùa hè.", "NO", "YES"),
            (144, "Question 144 (choose the best word to fill blank [144])",
             ["entirely", "often", "primarily", "together"], "C",
             "Câu sau nói một phần nhỏ hơn dành cho quảng cáo → tiền thu được chủ yếu (primarily) dùng để cải tạo công viên.", "NO", "YES"),
            (145, "Question 145 (choose the best option to fill blank [145])",
             ["promise", "promises", "promising", "promised"], "B",
             "Chủ ngữ số ít 'This event' chia hiện tại đơn → (B) promises to be great fun (hứa hẹn sẽ rất vui).", "NO", "YES"),
            (146, "Question 146 (choose the best sentence to fill blank [146])",
             ["You can help by disposing of all rubbish.",
              "The park was established 75 years ago.",
              "We hope you will be able to attend.",
              "Fern Park attracts over 20,000 visitors a year."], "C",
             "Câu kết thư mời tham dự sự kiện phù hợp nhất là (C) Chúng tôi hy vọng bạn sẽ có thể tham dự.", "NO", "YES"),
        ],
    },
]

PART7_PASSAGES = [
    {
        "title": "Questions 147-148 refer to the following form.",
        "content": (
            "Lastico Employee Badge Application Form\n"
            "To receive a new Lastico employee badge, please fill out the following form.\n"
            "Write in pen only. Please PRINT clearly.\n"
            "Name: LAURA CONSTANTINI | Division: CUSTOMER SUPPORT\n"
            "Employee No.: 2378 | Employed at Lastico since: FEB 10\n"
            "My previous badge: [X] expired  [ ] was lost  [ ] was damaged\n"
            "(Leave blank if you are applying for the first time)\n"
            "Submitted: AUG 2 | Signed: Constantini"
        ),
        "questions": [
            (147, "Why did Ms. Constantini fill out the form?",
             ["To authorize a charge to her credit card",
              "To be assigned to a new company division",
              "To request a document renewal",
              "To report lost equipment"], "C",
             "Bà đánh dấu ô 'expired' (thẻ cũ đã hết hạn) → xin gia hạn/cấp lại thẻ nhân viên (document renewal).", "NO", "YES"),
            (148, "What instructions are included?",
             ["Where to send the form",
              "How to complete the form",
              "When to submit the application",
              "What documentation to attach"], "B",
             "Hướng dẫn trên mẫu: 'Write in pen only. Please PRINT clearly.' và '(Leave blank if...)' → cách điền đơn.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 149-150 refer to the following advertisement.",
        "content": (
            "VACANCY\n"
            "The Golden Lagoon has been serving Montego Bay for 18 years. We are an award-winning restaurant "
            "with a reputation that spans the Caribbean. Currently we have vacancies for the position of waitstaff. "
            "Duties include taking customers' orders, serving food and beverages, preparing itemized bills, and "
            "accepting payments. Experience is preferred but not required. We offer an excellent hourly rate and "
            "flexible work schedule. Apply in person, supplying a resume and three employment references.\n\n"
            "The Golden Lagoon - Shahine Kincaid, Manager\n"
            "135 Concertina Dr., Montego Bay, Jamaica\n"
            "Business hours: Monday-Friday, 11:00 A.M.-11:00 P.M. | Saturday and Sunday, noon-10:00 P.M."
        ),
        "questions": [
            (149, "What is stated about The Golden Lagoon?",
             ["It is closed on Sundays.",
              "It regularly has positions available.",
              "It has been in business for over a decade.",
              "It was bought by Ms. Kincaid eighteen years ago."], "C",
             "Bài viết nêu: 'has been serving Montego Bay for 18 years' → hoạt động hơn một thập kỷ (over a decade).", "NO", "YES"),
            (150, "What is mentioned about job applicants?",
             ["They will be working on a fixed schedule.",
              "They must go to the restaurant to file their job request.",
              "They must have worked in a restaurant before.",
              "They will learn how to cook Jamaican dishes."], "B",
             "Chi tiết 'Apply in person' = ứng viên phải đến trực tiếp nhà hàng để nộp đơn.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 151-152 refer to the following e-mail.",
        "content": (
            "To: Staff | From: Asta Lindstrom | Subject: Reminder | Date: 11 April\n\n"
            "To All Staff:\n"
            "This is a reminder that the water in the Tolliver building will be temporarily shut off tomorrow at "
            "8 a.m. while repairs are completed. I understand that most employees who work in the building will be "
            "off-site at a software training session and will not be affected.\n"
            "For those of you who will be working in Tolliver tomorrow, the Hillcrest Water Department has assured "
            "me that the water will be off for no more than four hours. We will provide complimentary bottled water "
            "in the lobby for all staff during this time. The cafeteria will remain closed until the water has been "
            "turned on again. At that point meal service and food sales will resume. I apologize for the inconvenience.\n\n"
            "Sincerely,\nAsta Lindstrom, Facilities Manager"
        ),
        "questions": [
            (151, "What will happen tomorrow?",
             ["New computers will arrive.",
              "Maintenance work will be done.",
              "A new employment policy will take effect.",
              "The location of a training session will be announced."], "B",
             "Thông báo nói nước bị cắt 'while repairs are completed' → sẽ tiến hành công việc bảo trì/sửa chữa.", "NO", "YES"),
            (152, "What will employees NOT be able to do in the Tolliver building in the morning?",
             ["Use new software",
              "Drink bottled water",
              "Purchase food items",
              "Walk through the lobby"], "C",
             "Đoạn 2: 'The cafeteria will remain closed until the water has been turned on again. At that point meal service and food sales will resume.' → không thể mua đồ ăn vào buổi sáng.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 153-154 refer to the following text-message chain.",
        "content": (
            "Nicole Fernandez [12:23 P.M.]: Tad, this is just to let you know I'll be in Amherst next Monday.\n"
            "Tad Yates [12:25 P.M.]: What's going on?\n"
            "Nicole Fernandez [12:26 P.M.]: Our Amherst office requested a training session. Their instructor has to take an unexpected trip, and they need a substitute.\n"
            "Tad Yates [12:26 P.M.]: Did you manage to book a flight?\n"
            "Nicole Fernandez [12:27 P.M.]: Not on such short notice. I'll drive.\n"
            "Tad Yates [12:28 P.M.]: OK, good luck!"
        ),
        "questions": [
            (153, "What will Ms. Fernandez do next Monday?",
             ["Teach a training course",
              "Meet an instructor",
              "Go on a vacation",
              "Apply for a job"], "A",
             "Văn phòng Amherst cần buổi đào tạo và cần người dạy thay ('they need a substitute') → cô ấy sẽ dạy khóa đào tạo.", "NO", "YES"),
            (154, "At 12:27 P.M., what does Ms. Fernandez mean when she writes, \"Not on such short notice\"?",
             ["She will not arrive on time.",
              "She will not travel by plane.",
              "She cannot accept an invitation.",
              "She cannot make a payment."], "B",
             "Tad hỏi đã đặt chuyến bay chưa, Nicole đáp 'Not on such short notice. I'll drive.' → cô ấy sẽ không đi bằng máy bay.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 155-157 refer to the following e-mail.",
        "content": (
            "To: Jake Taera <jtaera@tritmail.com>\n"
            "From: Natalie Satter <nsatter@coldings.com>\n"
            "Subject: Information | Date: 30 September | Attachment: Coldings1\n\n"
            "Dear Mr. Taera:\n"
            "Welcome to the Coldings Home Store family! You have been hired as a sales associate. Your training "
            "session begins on 8 October at 8:30 A.M. at the Auckland store, 42 Crossbill Road. Please report to "
            "Human Resources to begin your orientation as a Coldings Home Store team member. During your first two "
            "weeks with our company, you will learn about our team approach and the many benefits of working at "
            "Coldings Home Store. You will be working from 8:30 A.M. to 5:00 P.M. After training, you might be "
            "assigned to a different work shift and you will be eligible for benefits including flexible days off, "
            "sick days, and our employee discount.\n"
            "Please sign and return the attached document indicating your willingness to accept the position as "
            "sales associate. Please let me know if you have any questions or need directions. I look forward to "
            "seeing you at the Auckland store on 8 October.\n\n"
            "Sincerely,\nNatalie Satter, Human Resources Coordinator"
        ),
        "questions": [
            (155, "What is the purpose of the e-mail?",
             ["To thank an employee",
              "To provide job information",
              "To explain a new policy",
              "To announce a special sales event"], "B",
             "Email chào mừng nhân viên mới và cung cấp chi tiết lịch đào tạo, giờ làm, quyền lợi → cung cấp thông tin công việc.", "NO", "YES"),
            (156, "According to Ms. Satter, what might happen after two weeks?",
             ["Mr. Taera's work schedule might change.",
              "Mr. Taera might be transferred to another location.",
              "The company might train Mr. Taera for a new responsibility.",
              "The company might mail Mr. Taera new benefits information."], "A",
             "'After training, you might be assigned to a different work shift' → lịch làm việc có thể thay đổi.", "NO", "YES"),
            (157, "What did Ms. Satter send with the e-mail?",
             ["A store map",
              "An events calendar",
              "A list of benefits",
              "An employment agreement"], "D",
             "Đoạn 2: 'Please sign and return the attached document indicating your willingness to accept the position' → hợp đồng/thỏa thuận nhận việc.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 158-160 refer to the following press release.",
        "content": (
            "For immediate release | Contact: Desmond Hawkes, Office of Public Relations | Tel: (02) 5555 6506 | E-mail: dhawkes@carlisle.org.au\n"
            "New Exhibition at Sydney's Carlisle Art Museum\n\n"
            "SYDNEY (3 June)—The Carlisle Art Museum's latest exhibition, Deep Waters, will open on 15 June. "
            "The exhibition will feature 38 realist and abstract paintings portraying the beauty and vastness of "
            "the world's oceans. All the works were created by Australian artists based in Sydney, and among them "
            "will be six by the critically acclaimed oil painter Harold Bernstein.\n"
            "The exhibition will run until 15 July. Tickets are $10. Museum visitors may view the exhibition between "
            "9 A.M. and 4 P.M. on Tuesdays, Wednesdays, and Thursdays, and between 2 P.M. and 9 P.M. on Fridays and "
            "Saturdays. On each day of the exhibition, at least one of the artists will be present and available to "
            "answer visitors' questions about the creative process. Mr. Bernstein will be available on 30 June only.\n"
            "On 23 July, the exhibition will open at the Muriel Art Gallery in Melbourne, where ocean-themed "
            "paintings from Melbourne artists will be added to the collection."
        ),
        "questions": [
            (158, "What is one purpose of the press release?",
             ["To advertise an upcoming art show",
              "To publicize paintings available for purchase",
              "To profile an art gallery owner",
              "To announce the opening of a new museum"], "A",
             "Thông cáo báo chí giới thiệu triển lãm nghệ thuật sắp khai mạc (Deep Waters) ngày 15/6.", "NO", "YES"),
            (159, "Who is Mr. Bernstein?",
             ["An art critic",
              "A museum director",
              "A public relations specialist",
              "An artist"], "D",
             "Bài nêu 'the critically acclaimed oil painter Harold Bernstein' → ông là một họa sĩ (artist).", "NO", "YES"),
            (160, "What is implied about the exhibition in Melbourne?",
             ["It will be open to the public in the evenings only.",
              "It will include more paintings than the exhibition in Sydney will.",
              "It will feature demonstrations of painting techniques by artists.",
              "It will include paintings of landscapes in addition to paintings of oceans."], "B",
             "Đoạn cuối: tại Melbourne 'ocean-themed paintings from Melbourne artists will be added to the collection' → sẽ có nhiều tranh hơn ở Sydney.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 161-163 refer to the following e-mail.",
        "content": (
            "From: evaluation@crawfordds.com | To: trosinsky@mailssen.com\n"
            "Subject: Crawford Design Contest | Date: April 2\n\n"
            "Dear Ms. Rosinsky,\n"
            "Thank you for entering the Crawford Design Studio Awards Contest. Today we received your project "
            "titled \"Old Rexto Factory Restoration,\" including a total of nine photographs and an 18-page description "
            "file. — [1] —. Your submission has been forwarded for further processing and has been assigned the entry "
            "number P1298. — [2] —.\n"
            "Your project will now be reviewed by a panel of judges, which consists of our in-house experts as well "
            "as outside designers. — [3] —. You will be able to check on the status of your entry via the "
            "\"Submissions Being Processed\" link in our Web site's Main Menu.\n"
            "Should you have any questions, please do not hesitate to call us. — [4] —.\n\n"
            "Kind regards,\nCrawford Design Studio"
        ),
        "questions": [
            (161, "What is the purpose of the e-mail?",
             ["To report missing documents",
              "To inquire about building costs",
              "To confirm receipt of materials",
              "To request additional photographs"], "C",
             "'Today we received your project titled...' → xác nhận đã nhận được hồ sơ/tài liệu dự thi.", "NO", "YES"),
            (162, "What is Ms. Rosinsky advised to do online?",
             ["Read the contest rules",
              "Obtain a map and directions",
              "Update her contact information",
              "Track the progress of her submission"], "D",
             "'check on the status of your entry via the ... link in our Web site's Main Menu' → theo dõi tiến độ bài dự thi.", "NO", "YES"),
            (163, "In which of the positions marked [1], [2], [3], and [4] does the following sentence best belong? \"Please use it when you contact us regarding your entry.\"",
             ["[1]", "[2]", "[3]", "[4]"], "B",
             "Đại từ 'it' thay cho 'the entry number P1298' vừa được nhắc ở câu trước vị trí [2].", "NO", "NO"),
        ],
    },
    {
        "title": "Questions 164-167 refer to the following article.",
        "content": (
            "May 5—Boston law firm Warner and Arnes announced this morning that it is merging with the Philadelphia "
            "law firm Hamilton Jones to create Warner, Hamilton, and Associates. With more than 655 attorneys, the "
            "merger will make this the largest law firm in the northeastern United States.\n"
            "\"This is a welcome merger of two well-managed firms who share similar corporate cultures and "
            "philosophies,\" said Andrea Warner, codirector of the former Warner and Arnes, who will serve as managing "
            "partner of Warner, Hamilton, and Associates. \"Our combined expertise makes Warner, Hamilton, and "
            "Associates uniquely placed to provide clients even higher levels of counsel and service. We look forward "
            "to continuing our practices in Boston and Philadelphia and expect to open yet another office in Hartford "
            "within the next twelve months.\"\n"
            "According to a press release, Ms. Warner has garnered attention through her representation of clients "
            "across the country in prominent cases involving workers' rights, equal pay, and social justice.\n"
            "The firm expects to keep all of its current lawyers and staff and will \"combine management teams made "
            "up of partners from each firm to ensure a seamless transition,\" the release said."
        ),
        "questions": [
            (164, "Why was the article written?",
             ["To profile the career of a prominent lawyer",
              "To promote legal services",
              "To discuss the joining of two firms",
              "To announce a firm's relocation"], "C",
             "Mở đầu bài báo đưa tin về việc sáp nhập ('merging') của hai công ty luật ở Boston và Philadelphia.", "NO", "YES"),
            (165, "What does Warner, Hamilton, and Associates plan to do?",
             ["Hire additional lawyers",
              "Expand to a third city",
              "Change its leadership",
              "Close its Philadelphia office"], "B",
             "Đoạn 2: tiếp tục ở Boston & Philadelphia và dự định mở thêm văn phòng ở Hartford → mở rộng sang thành phố thứ ba.", "NO", "YES"),
            (166, "What is suggested about Ms. Warner?",
             ["She is based in Hartford.",
              "She plans to retire soon.",
              "She sometimes offers free legal counsel.",
              "She is well-known nationally."], "D",
             "Đoạn 3: 'garnered attention through her representation of clients across the country' → nổi tiếng trên toàn quốc.", "NO", "YES"),
            (167, "The word \"seamless\" in paragraph 4, line 4, is closest in meaning to",
             ["in a single piece",
              "without problems",
              "in close range",
              "without hurry"], "B",
             "'a seamless transition' = quá trình chuyển đổi suôn sẻ, không gặp trở ngại (without problems).", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 168-171 refer to the following e-mail.",
        "content": (
            "To: maria_bellandini@pweb.net | From: thomas.mclaren@delicatessenmag.com\n"
            "Date: Tuesday, October 2 | Subject: Food Photography Article\n\n"
            "Dear Ms. Bellandini:\n"
            "I have some news regarding your article that is scheduled to be published in the next issue of "
            "Delicatessen Magazine. — [1] —. Yesterday, we learned that a major advertiser canceled their contract "
            "with us, and as a result, we will have to reduce the number of pages in our upcoming issue. This is "
            "extremely unfortunate, but we just do not have enough money without these ads to publish the magazine "
            "in its current format. — [2] —.\n"
            "We know that readers have enjoyed reading about your experiences in Italy. — [3] —. While your "
            "eight-page story about working as a food photographer is excellent, in order to fit in the slimmer issue, "
            "it will need to be cut by about thirty percent. Although I sincerely hope you agree to having your "
            "article published in our upcoming issue, I will understand if you would rather have the article published "
            "in full at a later time. However, I have to let you know that the magazine industry is not always the "
            "most stable business, and for this reason, I do not know if there will be space for your story in the "
            "future. — [4] —.\n"
            "Please let me know as soon as possible what you would like to do. Should you agree to edit the story, "
            "I will need the new version by Monday.\n\n"
            "Best regards,\nThomas McLaren, Editor-in-Chief"
        ),
        "questions": [
            (168, "What is implied about Delicatessen Magazine?",
             ["It plans to merge with another magazine.",
              "It gives discounted subscriptions to staff.",
              "It relies on advertisements for funding.",
              "It offers long-term contracts to writers."], "C",
             "'we just do not have enough money without these ads to publish the magazine' → phụ thuộc vào doanh thu quảng cáo.", "NO", "YES"),
            (169, "How would Ms. Bellandini most likely revise her article?",
             ["By making it shorter",
              "By changing the topic",
              "By adding more information",
              "By including more images of food"], "A",
             "'it will need to be cut by about thirty percent' → cần cắt ngắn bài viết lại.", "NO", "YES"),
            (170, "What does Mr. McLaren NOT suggest to Ms. Bellandini?",
             ["Her previous articles were well liked.",
              "She should submit her article to another magazine.",
              "Her article might not be published in full at a later date.",
              "She should notify him of her decision."], "B",
             "Các ý A, C, D đều được đề cập trực tiếp trong thư; tác giả KHÔNG bảo cô gửi bài cho tạp chí khác.", "NO", "YES"),
            (171, "In which of the positions marked [1], [2], [3], and [4] does the following sentence best belong? \"Of course, this is your choice, and I will respect whatever decision you make.\"",
             ["[1]", "[2]", "[3]", "[4]"], "D",
             "Sau khi nêu 2 lựa chọn và lưu ý về rủi ro chỗ trống trong tương lai ở cuối đoạn 2, câu chốt [4] thể hiện sự tôn trọng quyết định của cô ấy.", "NO", "NO"),
        ],
    },
    {
        "title": "Questions 172-175 refer to the following text-message chain.",
        "content": (
            "Delroy Gerew (1:29 P.M.): Hi, Ms. Chichester, we'd like to order another 10 shirts, featuring the company's name, Magnalook, and its logo. We need four small, two medium, and four large sizes. Could you fill the order by Friday?\n"
            "Nina Chichester (1:32 P.M.): That's two days from today, so a $75 rush-order fee will be added.\n"
            "Delroy Gerew (1:34 P.M.): How can we avoid the fee?\n"
            "Nina Chichester (1:36 P.M.): By choosing the standard 5-day production option. Your order would be ready Monday of next week.\n"
            "Delroy Gerew (1:38 P.M.): I guess it can't be helped. Since we have employees starting this Friday and you open at 8:00 A.M., can I pick up the shirts at that time?\n"
            "Nina Chichester (1:39 P.M.): Pick-up time is normally after 1:00 P.M., but I'll see to it they're ready by 8:00 A.M.\n"
            "Delroy Gerew (1:41 P.M.): Thank you. Actually, my assistant will be picking them up.\n"
            "Nina Chichester (1:42 P.M.): That's fine. Could you please e-mail me your logo again? The computer on which I had it stored crashed the other day and is awaiting repair.\n"
            "Delroy Gerew (1:44 P.M.): Will do. Thanks, and please charge the credit card you have on file for us."
        ),
        "questions": [
            (172, "What is suggested about the company Ms. Chichester works for?",
             ["It currently has no large-sized shirts in stock.",
              "It has filled an order for Mr. Gerew before.",
              "It offers discounts on large orders.",
              "It is open every evening."], "B",
             "Ông Gerew nói 'order another 10 shirts', 'charge the credit card you have on file', bà Chichester nói 'e-mail me your logo again' → từng làm đơn cho ông trước đây.", "NO", "YES"),
            (173, "Why is Mr. Gerew ordering new shirts?",
             ["Additional staff members have been hired.",
              "More were sold than had been anticipated.",
              "The company's logo has been changed.",
              "The style currently in use has become outdated."], "A",
             "'Since we have employees starting this Friday' → có nhân viên mới bắt đầu đi làm.", "NO", "YES"),
            (174, "At 1:38 P.M., what does Mr. Gerew mean when he writes, \"I guess it can't be helped\"?",
             ["He will pay a $75 rush-order fee.",
              "He will ask his assistant to help him.",
              "He will meet Ms. Chichester at 1:00 P.M.",
              "He will select the standard production option."], "A",
             "Vì nhân viên đi làm vào thứ Sáu nên không đợi tới thứ Hai được → chấp nhận trả phí làm gấp $75.", "NO", "YES"),
            (175, "What will Mr. Gerew likely do next?",
             ["Provide payment information to Ms. Chichester",
              "Schedule a meeting with Ms. Chichester",
              "Send an e-mail to Ms. Chichester",
              "Fix Ms. Chichester's computer"], "C",
             "Bà Chichester nhờ gửi lại logo qua email, ông đáp 'Will do.' → việc tiếp theo là gửi email kèm logo.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 176-180 refer to the following e-mail and notice.",
        "content": (
            "[Document 1: E-Mail Message]\n"
            "To: staffmailinglist@coltonmedical.org | From: Melvin Myers <mmyers@coltonmedical.org>\n"
            "Date: June 10 | Subject: Parking area reassignment\n\n"
            "Dear Colleagues:\n"
            "I just want to remind everyone that crews will begin construction on the new Colton Medical Nutrition "
            "Center on June 18. Effective June 15, parking areas F and G will be closed until August 20, when "
            "construction is expected to be completed. Staff currently assigned to park in areas F and G will be "
            "given temporary \"guest\" parking stickers and must park in the guest-parking garage. The Property "
            "Maintenance Office will place stickers in staff mailboxes by 4 P.M. today. The sticker should be "
            "displayed on the driver's side window of the vehicle.\n"
            "A construction access road will be created by closing the entrance and exit roads to parking areas F "
            "and G. This will also block access to the security building and the pond. However, a temporary "
            "alternative entranceway to those locations will be created. To help eliminate excessive traffic, please "
            "visit those places only when absolutely necessary. Take note that the Information Center at the main "
            "entrance will remain open during construction.\n"
            "Please e-mail me directly with any questions regarding parking stickers.\n"
            "Sincerely,\nMelvin Myers, Property Maintenance\n\n"
            "[Document 2: Notice]\n"
            "WELCOME TO COLTON MEDICAL CAMPUS INFORMATION CENTER — PLEASE CHECK IN BEFORE PROCEEDING\n"
            "ATTENTION STAFF: PARKING AREAS F & G CLOSED UNTIL SEPTEMBER 10\n"
            "Staff members who normally use these areas and who have not yet received a temporary parking sticker "
            "should request one at the security station. A valid access card and staff I.D. are required.\n"
            "Cars will be immediately towed away if parked next to pedestrian areas, including all walkways, "
            "temporary rest areas, and construction tents. Owners of cars parked in the garage without a sticker "
            "displayed on the window will be fined $25 per day.\n"
            "Security officers are available to assist you."
        ),
        "questions": [
            (176, "Why are parking areas being closed?",
             ["They are being resurfaced.",
              "They are being reserved for guests.",
              "An outdoor event will be held on them.",
              "A construction project is scheduled to begin."], "D",
             "Email nêu rõ: 'crews will begin construction on the new Colton Medical Nutrition Center on June 18.'", "NO", "YES"),
            (177, "According to the e-mail, who will receive a temporary parking sticker?",
             ["Anyone who is visiting the medical campus",
              "Anyone who usually parks in areas F and G",
              "Anyone who usually parks in the parking garage",
              "Anyone who requests one from the maintenance office"], "B",
             "'Staff currently assigned to park in areas F and G will be given temporary \"guest\" parking stickers.'", "NO", "YES"),
            (178, "Why should staff members limit their visits to the security building?",
             ["So that visitors can enjoy the pond",
              "So that fewer cars will be in the area",
              "So that security staff can monitor traffic",
              "So that visitors can get to the Information Center"], "B",
             "'To help eliminate excessive traffic, please visit those places only when absolutely necessary.' → giảm bớt lượng xe cộ.", "NO", "YES"),
            (179, "What changed after the e-mail was sent on June 10?",
             ["Which parking areas are being closed",
              "Where staff should park their vehicles",
              "Where parking stickers should be displayed",
              "How long some parking areas will be closed"], "D",
             "Email ghi đóng đến August 20; Thông báo sau đó đổi thành đóng đến September 10 → thay đổi thời gian đóng bãi đỗ.", "NO", "YES"),
            (180, "According to the notice, why might a staff member's car be towed?",
             ["If it is parked near a walkway",
              "If it is parked in the visitors' area",
              "If it does not display a parking sticker",
              "If it is parked in the garage after August 20"], "A",
             "'Cars will be immediately towed away if parked next to pedestrian areas, including all walkways...'", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 181-185 refer to the following survey and e-mail.",
        "content": (
            "[Document 1: Survey]\n"
            "Please take a few minutes to complete this survey about your shopping experience at Woodruff's. "
            "Indicate your answer using the 5-point scale (1=Strongly Disagree, 2=Disagree, 3=No Opinion, 4=Agree, 5=Strongly Agree):\n"
            "- The store was clean and organized in appearance. [4]\n"
            "- There was a wide selection of items in my size. [5]\n"
            "- There were dressing rooms available for me to use. [5]\n"
            "- The salespeople were courteous and attentive to me. [2]\n"
            "- The items were priced well compared to other stores. [5]\n"
            "- I am satisfied overall with my experience at Woodruff's. [4]\n"
            "Amount you spent on this purchase: $60 | Age: 36-45\n"
            "Name: Consuela Torres | E-mail: catorres81@aumail.co.au\n\n"
            "[Document 2: E-Mail Message]\n"
            "From: Customer Service <custserv@woodruff.co.au> | To: Consuela Torres <catorres81@aumail.co.au>\n"
            "Date: Friday, 27 April 2:40 P.M. | Subject: Survey | Attachment: Voucher\n\n"
            "Dear Ms. Torres:\n"
            "Thank you for taking the time to complete a survey about your recent experience at Woodruff's. "
            "We appreciate that so many people took the time to provide us with feedback since it helps us to "
            "improve the quality of our service.\n"
            "We were happy to learn that your overall experience shopping at Woodruff's was a positive one. However, "
            "we were sorry to see that you shared one area of dissatisfaction with a significant proportion of the "
            "customers who responded to the survey. I want you to know that we are taking the survey results seriously. "
            "We plan to improve this area with training soon.\n"
            "As an apology for our failure to meet high standards in all areas, I have attached a voucher for 15% "
            "off a future purchase (good for one year) at any of our three Clarksville locations. We look forward "
            "to serving you in the future.\n"
            "Sincerely,\nMarietta Passante"
        ),
        "questions": [
            (181, "What type of business is Woodruff's?",
             ["A computer software company",
              "A clothing store",
              "A mobile-phone service provider",
              "A consulting firm"], "B",
             "Khảo sát nhắc tới 'items in my size' và 'dressing rooms' (phòng thử đồ) → cửa hàng quần áo.", "NO", "YES"),
            (182, "With what statement about Woodruff's would Ms. Torres most likely agree?",
             ["It is located close to her home.",
              "It has a large staff.",
              "It is relatively inexpensive.",
              "It is open later than other businesses."], "C",
             "Bà chấm điểm 5 (Strongly Agree) cho câu 'The items were priced well compared to other stores.' → giá tương đối phải chăng.", "NO", "YES"),
            (183, "In the e-mail, the word \"appreciate\" in paragraph 1, line 2, is closest in meaning to",
             ["increase", "order", "understand", "value"], "D",
             "'appreciate that so many people took the time' = trân trọng / đánh giá cao (value).", "NO", "YES"),
            (184, "What most likely is Woodruff's planning to do?",
             ["Teach its employees to be more friendly and helpful to customers",
              "Make the workplace cleaner and more organized",
              "Open an additional location in Clarksville",
              "Offer a discount voucher to all customers who complete a survey"], "A",
             "Mục duy nhất bị chấm điểm 2 (Disagree) là 'The salespeople were courteous and attentive', và email nói sẽ đào tạo lại ('training').", "NO", "YES"),
            (185, "What is suggested about the survey?",
             ["It has been taken by many customers.",
              "It was created by Ms. Passante.",
              "It is accessible on the company Web site.",
              "It has been in use for one year."], "A",
             "Email viết: 'so many people took the time to provide us with feedback' → nhiều khách hàng đã làm khảo sát.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 186-190 refer to the following invoice and e-mails.",
        "content": (
            "[Document 1: Invoice]\n"
            "McGivern Wholesale | 1486 Beden Trail, Brampton ON L6R 2K7 | 905-555-0158 | www.mcgivernwholesale.ca\n"
            "Ordered By: Deshauna's Creations | Order Date: October 12\n"
            "Item | Item Name | Quantity | Price Each | Amount\n"
            "14L | 3 m table linens, cream | 4 | $26.00 | $104.00\n"
            "17P | 25 cm dinner plates, pale blue | 40 | $4.40 | $176.00\n"
            "18S | 50 cm serving dishes, white | 20 | $7.95 | $159.00\n"
            "21G | 350 ml water goblets, amber | 40 | $3.25 | $130.00\n"
            "Subtotal: $569.00 | Tax (HST): $73.97 | Shipping: $30.00 | Total: $672.97\n"
            "Payment is due upon receipt.\n\n"
            "[Document 2: First E-mail]\n"
            "To: Pete McGivern <pete.mcgivern@mcgivernwholesale.ca>\n"
            "From: Deshauna Jacques <deshaunajacques@deshaunascreations.ca>\n"
            "Subject: October order | Date: October 17\n"
            "Dear Mr. McGivern,\n"
            "I received my October order, but there were some errors. I received 20 dinner plates instead of 40, and "
            "seven water goblets arrived with cracks in the glass. Have you switched shipping carriers recently?\n"
            "I have been a loyal customer since you opened five years ago, and never before have I experienced "
            "problems with an order. Incidentally, you might like to know that I spoke this morning with Ed Salek, "
            "owner of nearby Salek's Cafe. He mentioned that his last delivery from you had some mistakes too.\n"
            "How soon can you fix my order? I have three parties coming up next week, so I need these items quickly.\n"
            "Sincerely,\nDeshauna Jacques\n\n"
            "[Document 3: Second E-mail]\n"
            "To: Deshauna Jacques <deshaunajacques@deshaunascreations.ca>\n"
            "From: Pete McGivern <pete.mcgivern@mcgivernwholesale.ca>\n"
            "Subject: Re: October order | Date: October 17\n"
            "Dear Ms. Jacques,\n"
            "I was very sorry to learn about your order, and about Mr. Salek's as well; I will extend my apology "
            "to him today. You are a valued customer, and I am embarrassed that you received such a poor shipment. "
            "We are in the middle of moving to a new warehouse, and it has not gone as smoothly as I had hoped. "
            "Regardless, I want to make amends as soon as possible. I have put in an order to correct the mistakes, "
            "and I hope you will accept a 15 percent discount on your next shipment. Just use code 15D when placing your order.\n"
            "Please let me know if there is anything else I can do to correct this.\n"
            "Yours sincerely,\nPete McGivern"
        ),
        "questions": [
            (186, "Why was the first e-mail sent?",
             ["To ask for customer feedback",
              "To seek a solution to a problem",
              "To request a refund on an item",
              "To cancel an order for tableware"], "B",
             "Bà Deshauna báo thiếu đĩa và vỡ ly, rồi hỏi 'How soon can you fix my order?' → tìm giải pháp khắc phục sự cố.", "NO", "YES"),
            (187, "What item was received damaged?",
             ["14L", "17P", "18S", "21G"], "D",
             "Email 1: 'seven water goblets arrived with cracks in the glass.' Đối chiếu hóa đơn: water goblets có mã 21G.", "NO", "YES"),
            (188, "In the second e-mail, the word \"extend\" in paragraph 1, line 1, is closest in meaning to",
             ["offer", "delay", "continue", "increase"], "A",
             "'extend my apology to him' = gửi lời xin lỗi (offer my apology).", "NO", "YES"),
            (189, "What is NOT indicated about McGivern Wholesale?",
             ["It does business with restaurants.",
              "It is changing the location of a facility.",
              "It has been operating for five years.",
              "It is revising its price list."], "D",
             "Salek's Cafe chứng tỏ bán cho nhà hàng (A); moving warehouse (B); opened five years ago (C). Không hề nói đang sửa bảng giá (D).", "NO", "YES"),
            (190, "What will McGivern Wholesale give to Ms. Jacques?",
             ["A rebate on shipping charges",
              "An extra package of table linens",
              "A reduced price on her next order",
              "An updated invoice"], "C",
             "'accept a 15 percent discount on your next shipment. Just use code 15D' → giảm giá cho đơn hàng kế tiếp.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 191-195 refer to the following form, notice, and e-mail.",
        "content": (
            "[Document 1: Cost Estimate Form]\n"
            "Reddford Construction | 450 Matilda Drive, Lexington, Kentucky 40502\n"
            "Date: March 15 | Cost Estimate No.: 50190\n"
            "Prepared for: Jenny Choi, 518 Buffalo Springs Road | Prepared by: Gabriel Nunez\n"
            "Description | Amount | Cost\n"
            "- Unglazed ceramic floor tiles (@ $2.49/tile) | 400 | $996.00\n"
            "- Premium bright white grout (@ $32.99/gallon) | 5 | $164.95\n"
            "- Labor for preparation, installation, and cleanup (@ $35/hour) | 16 | $560.00\n"
            "ESTIMATE TOTAL: $1,720.95\n"
            "All estimates are valid for one month unless otherwise specified.\n\n"
            "[Document 2: Notice]\n"
            "New Lexington City Ordinance\n"
            "As of March 30, all construction companies must have a building permit ($100 for residential buildings; "
            "$300 for commercial buildings) before beginning a renovation project for each client. To complete an "
            "application for your construction project, contact City Hall at 859-555-0103.\n\n"
            "[Document 3: E-mail]\n"
            "To: Gabriel Nunez <gnunez@reddfordcon.com> | From: Jenny Choi <jchoi86@citymail.com>\n"
            "Date: Friday, April 2 10:12 A.M. | Subject: Permits\n\n"
            "Dear Mr. Nunez:\n"
            "I'm writing concerning the job in my dining room that I'd like to contract you for. I'd like work to "
            "begin on April 10, but after looking at the estimate you sent me, I have a question about your "
            "calculation of the total cost. Specifically, does your estimate take into account any permits that "
            "would be needed for the job? A colleague told me that there is an ordinance that went into effect last "
            "month requiring building permits for any renovation project. I really liked the job you did installing "
            "carpeting and painting in my living room last year, and I would prefer to work with a company that I "
            "know. However, I am on a tight budget, so I need to consider the charge for the building permit in the "
            "overall cost of the project. Could you please get back to me at your earliest convenience?\n"
            "Sincerely,\nJenny Choi"
        ),
        "questions": [
            (191, "On April 10, what work does Ms. Choi want Mr. Nunez to do for her?",
             ["Deliver furniture",
              "Install tiles",
              "Clean the living room carpets",
              "Paint the dining room walls"], "B",
             "Báo giá gồm 400 viên gạch lát sàn ('ceramic floor tiles'), keo chà ron và công lắp đặt cho phòng ăn → lát gạch.", "NO", "YES"),
            (192, "What will happen after April 15?",
             ["Ms. Choi's application will be reviewed.",
              "Ms. Choi will receive a final bill.",
              "The new city ordinance will go into effect.",
              "The cost estimate will become invalid."], "D",
             "Báo giá ngày March 15 và ghi 'valid for one month' → sau ngày April 15 báo giá sẽ hết hiệu lực.", "NO", "YES"),
            (193, "How much will likely be added to Ms. Choi's estimate?",
             ["$32.99", "$35.00", "$100.00", "$300.00"], "C",
             "Đây là công trình nhà ở (phòng ăn / phòng khách tại nhà riêng) → phí giấy phép nhà ở (residential buildings) là $100.00.", "NO", "YES"),
            (194, "In the e-mail, the word \"contract\" in paragraph 1, line 1, is closest in meaning to",
             ["reduce", "retain", "collect", "purchase"], "B",
             "'contract you for (the job)' = thuê/giữ dịch vụ của công ty (retain).", "NO", "YES"),
            (195, "What does Ms. Choi indicate about Reddford Construction?",
             ["She has hired them for a job before.",
              "She needs to reschedule an appointment with them.",
              "She thinks that their prices are too high.",
              "She believes that they bought too many tiles."], "A",
             "'I really liked the job you did installing carpeting and painting in my living room last year' → từng thuê công ty trước đây.", "NO", "YES"),
        ],
    },
    {
        "title": "Questions 196-200 refer to the following article, e-mail, and text message.",
        "content": (
            "[Document 1: Article — Cardiff Daily Times, In Brief—20 March]\n"
            "As reported earlier this year, Gold Kettle Grocery is opening an additional regional distribution centre "
            "in Cardiff. Construction was postponed for a time because of an unanticipated problem related to the "
            "ground conditions on the site. However, the problem has been resolved, and the 40,000-square-metre "
            "centre should be fully operational in June. The grand opening is planned for the fourth of June. The "
            "warehouse has a special area with state-of-the-art equipment to store foods that need to be kept frozen "
            "or cool. The site will also include loading bays and offices.\n"
            "The distribution centre is expected to create more than 400 new jobs, according to Myles Simler, vice "
            "president of operations. Because of the size and scope of the project, a variety of jobs will be needed, "
            "from warehouse loaders and drivers to clerical positions.\n\n"
            "[Document 2: E-mail]\n"
            "To: Myles Simler <msimler@goldkettle.co.uk> | From: Raadhika Baral <rbaral@goldkettle.co.uk>\n"
            "Subject: Information | Date: 26 June | Attachment: Notification comparison\n\n"
            "Dear Myles:\n"
            "Thanks for giving me a lift to the grand opening earlier this month. I do not believe I have ever seen "
            "such a well-planned event. We should send Ping Chen something to show him our appreciation for organising it.\n"
            "Now that the centre in Cardiff has been open for a few weeks, I think we should consider hiring a company "
            "that forwards automatic notifications to employees' mobile phones. Such a service would allow us to get "
            "messages to them quickly and also prevent mistakes with shipments. I have a contact who has worked in "
            "customer service at Calls For You. I think it's a good company, but Raven Notifications also looks good, "
            "and their rates are lower. I have attached information about both companies to help you decide which one "
            "we might use. Let me know what you think.\n"
            "Sincerely,\nRaadhika Baral\n\n"
            "[Document 3: Text Message — Raven Notifications, 11:43 A.M.]\n"
            "To Gold Kettle Employees—The frozen-goods shipment scheduled to arrive on Tuesday will not arrive until "
            "Wednesday. Employees who had volunteered to work additional hours on Tuesday night at the Cardiff "
            "distribution centre will not be needed. However, we will need additional help for the overnight shift "
            "on Wednesday night. If you are interested in working additional hours at that time, please contact "
            "Becca Johnston in Human Resources."
        ),
        "questions": [
            (196, "What is the purpose of the article?",
             ["To provide an update on a local project",
              "To discuss state-of-the-art warehouse equipment",
              "To report on local businesses that plan to hire more workers",
              "To explain difficulties encountered on a construction project"], "A",
             "Mở đầu 'As reported earlier this year...' rồi cập nhật tình hình giải quyết sự cố nền đất và lịch khai trương tháng 6.", "NO", "YES"),
            (197, "In the article, the word \"scope\" in paragraph 2, line 4, is closest in meaning to",
             ["instrument used for viewing",
              "evaluation",
              "time of completion",
              "extent"], "D",
             "'the size and scope of the project' = quy mô và phạm vi (extent).", "NO", "YES"),
            (198, "What is most likely true about the Cardiff distribution center?",
             ["It had a problem with food storage.",
              "Its grand opening was successful.",
              "Mr. Simler was recently hired there.",
              "Ms. Baral was unhappy with its service."], "B",
             "Email viết: 'Thanks for giving me a lift to the grand opening... I do not believe I have ever seen such a well-planned event.' → buổi khai trương rất thành công.", "NO", "YES"),
            (199, "What company was chosen by Mr. Simler?",
             ["The company that Ms. Baral's contact works for",
              "The company with the most reliable customer-service representatives",
              "The company that has lower rates than a competitor",
              "The company with an overnight call center"], "C",
             "Tin nhắn thứ 3 gửi qua dịch vụ 'Raven Notifications', mà email 2 cho biết Raven có mức giá thấp hơn ('their rates are lower').", "NO", "YES"),
            (200, "What does the text message ask employees who want additional work to do?",
             ["Arrive on Tuesday night",
              "Contact the personnel office",
              "Reply to the message with the hours they can work",
              "Go to a different distribution center"], "B",
             "'please contact Becca Johnston in Human Resources' → liên hệ phòng Nhân sự (personnel office).", "NO", "YES"),
        ],
    },
]


def add_tag(doc: Document, tag_name: str, value: str = "", bold_color: RGBColor | None = None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r_tag = p.add_run(f"[{TAG}_{tag_name}]")
    r_tag.bold = True
    r_tag.font.name = "Calibri"
    r_tag.font.size = Pt(10.5)
    r_tag.font.color.rgb = bold_color or RGBColor(0x1E, 0x40, 0xAF)
    if value != "":
        r_val = p.add_run(f" {value}")
        r_val.font.name = "Calibri"
        r_val.font.size = Pt(10.5)
    return p


def write_question(doc: Document, q_tuple):
    q_num, q_text, opts, ans, hint, shuf_q, shuf_a = q_tuple
    add_tag(doc, "Q_START", "", RGBColor(0x0F, 0x17, 0x2A))
    add_tag(doc, "Q_NUM", str(q_num))
    add_tag(doc, "Q_TEXT", q_text)
    for letter, opt_text in zip(["A", "B", "C", "D"], opts):
        add_tag(doc, f"OPT_{letter}", opt_text)
    add_tag(doc, "ANSWER", ans, RGBColor(0x16, 0xA3, 0x4A))
    add_tag(doc, "HINT", hint, RGBColor(0x47, 0x55, 0x69))
    add_tag(doc, "SHUFFLE_Q", shuf_q, RGBColor(0x0E, 0xA5, 0xE9))
    add_tag(doc, "SHUFFLE_A", shuf_a, RGBColor(0x0E, 0xA5, 0xE9))
    add_tag(doc, "Q_END", "", RGBColor(0x0F, 0x17, 0x2A))
    doc.add_paragraph()


def main():
    doc = Document()

    # Document Header
    title = doc.add_heading("ĐỀ THI TOEIC READING TEST 03 (ĐỊNH DẠNG CHUẨN TAGS)", level=1)
    title.runs[0].font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    info = doc.add_paragraph()
    info.add_run(f"Sinh viên thực hiện: Nguyễn Phan Quang — MSSV: {TAG}\n").bold = True
    info.add_run(
        "Cấu trúc file tuân thủ bộ thẻ chuẩn bắt đầu bằng [2386400042_...] bao gồm: "
        "nội dung đề thi/câu trả lời, đáp án đúng, gợi ý câu trả lời, thẻ cho phép hoán vị câu hỏi và hoán vị đáp án."
    )

    doc.add_paragraph()
    # Exam Metadata Tags
    add_tag(doc, "EXAM_TITLE", "TOEIC Reading Test 03 (RC03)", RGBColor(0xDC, 0x26, 0x26))
    add_tag(doc, "DURATION", "75", RGBColor(0xDC, 0x26, 0x26))
    add_tag(
        doc,
        "DESCRIPTION",
        "Đề thi TOEIC Reading thực tế (RC Test 03 - 100 câu gồm Part 5, Part 6 và Part 7). Thời gian làm bài 75 phút.",
        RGBColor(0xDC, 0x26, 0x26),
    )
    doc.add_paragraph()

    # PART 5
    doc.add_heading("PART 5 — INCOMPLETE SENTENCES (Questions 101–130)", level=2)
    add_tag(doc, "PART", "5", RGBColor(0x7C, 0x3A, 0xED))
    doc.add_paragraph()
    for q in PART5:
        write_question(doc, q)

    # PART 6
    doc.add_heading("PART 6 — TEXT COMPLETION (Questions 131–146)", level=2)
    add_tag(doc, "PART", "6", RGBColor(0x7C, 0x3A, 0xED))
    doc.add_paragraph()
    for passage in PART6_PASSAGES:
        add_tag(doc, "PASSAGE_START", "", RGBColor(0xD9, 0x77, 0x06))
        add_tag(doc, "PASSAGE_TITLE", passage["title"], RGBColor(0xB4, 0x53, 0x09))
        add_tag(doc, "PASSAGE_CONTENT", passage["content"], RGBColor(0xB4, 0x53, 0x09))
        add_tag(doc, "PASSAGE_END", "", RGBColor(0xD9, 0x77, 0x06))
        doc.add_paragraph()
        for q in passage["questions"]:
            write_question(doc, q)

    # PART 7
    doc.add_heading("PART 7 — READING COMPREHENSION (Questions 147–200)", level=2)
    add_tag(doc, "PART", "7", RGBColor(0x7C, 0x3A, 0xED))
    doc.add_paragraph()
    for passage in PART7_PASSAGES:
        add_tag(doc, "PASSAGE_START", "", RGBColor(0xD9, 0x77, 0x06))
        add_tag(doc, "PASSAGE_TITLE", passage["title"], RGBColor(0xB4, 0x53, 0x09))
        add_tag(doc, "PASSAGE_CONTENT", passage["content"], RGBColor(0xB4, 0x53, 0x09))
        add_tag(doc, "PASSAGE_END", "", RGBColor(0xD9, 0x77, 0x06))
        doc.add_paragraph()
        for q in passage["questions"]:
            write_question(doc, q)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))

    all_nums = [q[0] for q in PART5]
    for p in PART6_PASSAGES + PART7_PASSAGES:
        all_nums.extend(q[0] for q in p["questions"])
    assert len(all_nums) == 100, f"Expected 100 questions, got {len(all_nums)}"
    assert all_nums == list(range(101, 201)), "Question numbers must be 101..200 sequential"
    print(f"Generated {OUTPUT_PATH} successfully: {len(all_nums)} questions (P5={len(PART5)}, P6={len(PART6_PASSAGES)} passages, P7={len(PART7_PASSAGES)} passages)")


if __name__ == "__main__":
    main()

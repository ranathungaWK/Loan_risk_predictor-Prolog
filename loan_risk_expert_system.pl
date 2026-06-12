% LOAN APPROVAL EXPERT SYSTEM

:- discontiguous customer_age/2.
:- discontiguous customer_income/2.
:- discontiguous customer_credit_score/2.
:- discontiguous customer_employment/2.
:- discontiguous customer_existing_debt/2.
:- discontiguous loan_amount_requested/2.
:- discontiguous loan_purpose/2.

% CUSTOMER FACTS


customer_age(john,35).
customer_age(mary,28).
customer_age(david,45).
customer_age(sarah,22).
customer_age(mike,19).

customer_income(john,5000).
customer_income(mary,3200).
customer_income(david,8000).
customer_income(sarah,2500).
customer_income(mike,1500).

% Banks usually calculate credit scores using factors such as:-

% Past loan repayments
% Credit card payment history
% Outstanding debts
% Number of loans taken
% Length of credit history
% Loan defaults or missed payments

customer_credit_score(john,720).
customer_credit_score(mary,680).
customer_credit_score(david,790).
customer_credit_score(sarah,610).
customer_credit_score(mike,550).

customer_employment(john,employed).
customer_employment(mary,self_employed).
customer_employment(david,employed).
customer_employment(sarah,employed).
customer_employment(mike,unemployed).

customer_existing_debt(john,800).
customer_existing_debt(mary,1200).
customer_existing_debt(david,1500).
customer_existing_debt(sarah,600).
customer_existing_debt(mike,500).

loan_amount_requested(john,20000).
loan_amount_requested(mary,15000).
loan_amount_requested(david,30000).
loan_amount_requested(sarah,10000).
loan_amount_requested(mike,8000).

loan_purpose(john,home).
loan_purpose(mary,business).
loan_purpose(david,education).
loan_purpose(sarah,vehicle).
loan_purpose(mike,personal).


% EXISTING USER LISTS (ARRAYS)

approved_list([david, nimal]).
rejected_list([mike, kalindu]).


% DTI CALCULATION
% Debt To Income Ratio


calculate_dti(Customer,DTI) :-

    customer_existing_debt(Customer,Debt),
    customer_income(Customer,Income),
    DTI is (Debt / Income) * 100.


% MONTHLY REPAYMENT
% Assume loan period = 36 months


monthly_repayment(Customer,Repayment) :-
    loan_amount_requested(Customer,Loan),
    Repayment is Loan / 36.


% CREDIT RISK CLASSIFICATION

credit_risk(Customer,low_risk) :-
    customer_credit_score(Customer,Score),
    Score >= 750.

credit_risk(Customer,medium_risk) :-

    customer_credit_score(Customer,Score),
    Score >= 650,
    Score < 750.

credit_risk(Customer,high_risk) :-
    customer_credit_score(Customer,Score),
    Score >= 600,
    Score < 650.

credit_risk(Customer,very_high_risk) :-
    customer_credit_score(Customer,Score),
    Score < 600.


% LOAN PURPOSE RISK

purpose_risk(Customer,low_risk) :-
    loan_purpose(Customer,home).

purpose_risk(Customer,low_risk) :-
    loan_purpose(Customer,education).

purpose_risk(Customer,medium_risk) :-
    loan_purpose(Customer,business).

purpose_risk(Customer,medium_risk) :-
    loan_purpose(Customer,vehicle).

purpose_risk(Customer,high_risk) :-
    loan_purpose(Customer,personal).


% PRE-APPROVED / PRE-REJECTED RULES (LIST MEMBERSHIP)

loan_decision(Customer, approved,
'Automatic Approval - Customer in the approved list') :-
    approved_list(Approved),
    member(Customer, Approved).

loan_decision(Customer, rejected,
'Automatic Rejection - Customer in the rejected list') :-
    rejected_list(Rejected),
    member(Customer, Rejected).


% STRONG APPROVAL

loan_decision(Customer,approved,
'Strong Approval - Excellent financial profile') :-

    customer_age(Customer,Age),
    Age >= 21,

    customer_income(Customer,Income),
    Income >= 2000,

    customer_employment(Customer,Status),
    Status \= unemployed,

    customer_credit_score(Customer,Score),
    Score >= 600,

    calculate_dti(Customer,DTI),
    DTI < 40,

    monthly_repayment(Customer,Repayment),

    customer_existing_debt(Customer,Debt),

    Total is Debt + Repayment,

    Total < Income * 0.5,

    credit_risk(Customer,low_risk),

    purpose_risk(Customer,low_risk).


% CONDITIONAL APPROVAL


loan_decision(Customer,conditional_approval,
'Conditional Approval - Moderate risk profile') :-

    customer_age(Customer,Age),
    Age >= 21,

    customer_income(Customer,Income),
    Income >= 2000,

    customer_employment(Customer,Status),
    Status \= unemployed,

    customer_credit_score(Customer,Score),
    Score >= 600,

    calculate_dti(Customer,DTI),
    DTI < 40,

    monthly_repayment(Customer,Repayment),

    customer_existing_debt(Customer,Debt),

    Total is Debt + Repayment,

    Total < Income * 0.5,

    credit_risk(Customer,medium_risk).


% CAUTIOUS APPROVAL

loan_decision(Customer,cautious_approval,
'Cautious Approval - Additional monitoring required') :-

    customer_age(Customer,Age),
    Age >= 21,

    customer_income(Customer,Income),
    Income >= 2000,

    customer_credit_score(Customer,Score),
    Score >= 600,

    customer_employment(Customer,Status),
    Status \= unemployed,

    purpose_risk(Customer,low_risk),

    monthly_repayment(Customer,Repayment),

    customer_existing_debt(Customer,Debt),

    Total is Debt + Repayment,

    Total < Income * 0.5.


% REJECTION RULE 1
% Failed minimum requirements

loan_decision(Customer,rejected,
'Failed minimum eligibility requirements') :-

    (
        customer_age(Customer,Age),
        Age < 21
    ;

        customer_income(Customer,Income),
        Income < 2000
    ;

        customer_employment(Customer,unemployed)
    ;

        customer_credit_score(Customer,Score),
        Score < 600
    ).

% Triggers when any of these conditions are true:

% Age < 21
% Income < 2000
% Employment status = unemployed
% Credit score < 600

% REJECTION RULE 2
% Loan not affordable

loan_decision(Customer,rejected,
'Loan is not affordable') :-

    customer_income(Customer,Income),

    monthly_repayment(Customer,Repayment),

    customer_existing_debt(Customer,Debt),

    Total is Debt + Repayment,

    Total >= Income * 0.5.

% Triggers when:

% Total >= Income * 0.5

% REJECTION RULE 3
% High Risk Customer

loan_decision(Customer,rejected,
'Risk profile does not qualify for approval') :-

    credit_risk(Customer,high_risk).

% Triggers When
% High risk for credit score 


% REJECTION RULE 4
% Very High Risk Customer

loan_decision(Customer,rejected,
'Very high credit risk') :-

    credit_risk(Customer,very_high_risk).


% SHOW DECISION FOR ONE CUSTOMER

show_decision(Customer) :-

    loan_decision(Customer,Decision,Reason),

    !,

    write('Customer : '),
    write(Customer), nl,

    write('Decision : '),
    write(Decision), nl,

    write('Reason : '),
    write(Reason), nl.


% ANALYZE ONE CUSTOMER

analyze_customer(Customer) :-

    customer_income(Customer,Income),

    calculate_dti(Customer,DTI),

    credit_risk(Customer,Risk),

    loan_decision(Customer,Decision,Reason),

    !,

    write('Customer : '),
    write(Customer), nl,

    write('Income : '),
    write(Income), nl,

    write('DTI (%) : '),
    write(DTI), nl,

    write('Credit Risk : '),
    write(Risk), nl,

    write('Decision : '),
    write(Decision), nl,

    write('Reason : '),
    write(Reason), nl,

    nl.


% ANALYZE ALL CUSTOMERS

analyze_all :-

    analyze_customer(john),

    analyze_customer(mary),

    analyze_customer(david),

    analyze_customer(sarah),

    analyze_customer(mike),

    analyze_customer(kalindu),

    analyze_customer(nimal).


% INTERACTIVE MENU INTERFACE

start :-
    write('--------------------------------------------------'), nl,
    write('      LOAN APPROVAL EXPERT SYSTEM                 '), nl,
    write('--------------------------------------------------'), nl,
    write('1. Analyze a specific customer'), nl,
    write('2. Analyze all customers'), nl,
    write('3. Check if customer is in approved/rejected list'), nl,
    write('4. Exit'), nl,
    write('Enter your choice (1-4, followed by a dot): '),
    read(Choice),
    handle_choice(Choice).

handle_choice(1) :-
    write('Enter customer name (followed by a dot): '),
    read(Customer),
    ( analyze_customer(Customer) ; write('Customer not found or analysis failed.'), nl ),
    nl, start.

handle_choice(2) :-
    analyze_all,
    nl, start.

handle_choice(3) :-
    write('Enter customer name (followed by a dot): '),
    read(Customer),
    check_list_status(Customer),
    nl, start.

handle_choice(4) :-
    write('Exiting...'), nl.

handle_choice(_) :-
    write('Invalid choice, please try again.'), nl,
    nl, start.

check_list_status(Customer) :-
    approved_list(Approved),
    member(Customer, Approved),
    !,
    write('Customer '), write(Customer), write(' is in the APPROVED list.'), nl.

check_list_status(Customer) :-
    rejected_list(Rejected),
    member(Customer, Rejected),
    !,
    write('Customer '), write(Customer), write(' is in the REJECTED list.'), nl.

check_list_status(Customer) :-
    write('Customer '), write(Customer), write(' is NOT in any predefined list.'), nl.


% SAMPLE QUERIES

% ?- calculate_dti(john,DTI).
%
% ?- credit_risk(mary,Risk).
%
% ?- loan_decision(john,Decision,Reason).
%
% ?- show_decision(john).
%
% ?- analyze_customer(john).
%
% ?- analyze_all.

% CUSTOMER: kalindu
customer_age(kalindu,23).
customer_income(kalindu,100000).
customer_credit_score(kalindu,350).
customer_employment(kalindu,employed).
customer_existing_debt(kalindu,300).
loan_amount_requested(kalindu,400).
loan_purpose(kalindu,home).

% CUSTOMER: nimal
customer_age(nimal,35).
customer_income(nimal,6000).
customer_credit_score(nimal,765).
customer_employment(nimal,employed).
customer_existing_debt(nimal,300).
loan_amount_requested(nimal,10000).
loan_purpose(nimal,home).
